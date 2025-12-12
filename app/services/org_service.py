from app.database import master_db, connection
from app.utils.slugify import make_safe_name
from app.utils.hashing import hash_password
from datetime import datetime
from typing import Optional

class OrgService:
    def __init__(self, mongo_uri: str = None):
        self.client = connection.get_client()
        self.master_db = connection.get_master_db()
        self.mongo_uri = mongo_uri  # for metadata storage

    async def create_organization(self, org_name: str, admin_email: str, admin_password: str) -> dict:
        safe_name = make_safe_name(org_name)
        # ensure uniqueness - master_db has unique index, but check here for friendly error
        existing = await master_db.find_organization_by_name(safe_name)
        if existing:
            raise ValueError("Organization already exists")

        # decide tenant DB name
        tenant_db_name = f"tenant_{safe_name}"

        # create tenant DB and an initial collection (optional)
        tenant_db = self.client[tenant_db_name]
        # seed a marker collection to ensure DB exists
        await tenant_db["__tenant_meta"].insert_one({"created_at": datetime.utcnow()})

        # create admin record
        hashed = hash_password(admin_password)
        admin_doc = {
            "email": admin_email,
            "password": hashed,
            "org_name": safe_name,
            "created_at": datetime.utcnow()
        }
        admin_id = await master_db.insert_admin(admin_doc)

        # store organization metadata including connection details
        org_doc = {
            "name": safe_name,
            "db_name": tenant_db_name,
            "connection_uri": self.mongo_uri or connection.get_client().address[0] if hasattr(connection.get_client(), "address") else None,
            "admin_id": admin_id,
            "collection_prefix": f"org_{safe_name}",
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
            "status": "active"
        }
        org_id = await master_db.insert_organization(org_doc)
        return {"name": safe_name, "db_name": tenant_db_name, "admin_id": str(admin_id), "org_id": str(org_id)}

    async def get_organization(self, org_name: str) -> dict:
        safe_name = make_safe_name(org_name)
        org = await master_db.find_organization_by_name(safe_name)
        if not org:
            raise ValueError("Organization not found")
        # return relevant metadata
        return {
            "name": org["name"],
            "db_name": org.get("db_name"),
            "connection_uri": org.get("connection_uri"),
            "admin_id": str(org["admin_id"]),
            "created_at": org.get("created_at"),
            "updated_at": org.get("updated_at"),
            "status": org.get("status")
        }

    async def update_organization_name(self, old_name: str, new_name: str, requesting_admin: dict, drop_old: bool = False) -> dict:
        old_safe = make_safe_name(old_name)
        new_safe = make_safe_name(new_name)
        if old_safe == new_safe:
            raise ValueError("Old and new names are same")

        org = await master_db.find_organization_by_name(old_safe)
        if not org:
            raise ValueError("Organization not found")

        # only org admin can rename (requesting_admin is admin DB doc)
        if str(org["admin_id"]) != str(requesting_admin["_id"]):
            raise PermissionError("Not authorized to update this organization")

        # ensure new_safe not taken
        if await master_db.find_organization_by_name(new_safe):
            raise ValueError("Desired new organization name already exists")

        # new tenant DB name and move/copy data
        old_db_name = org["db_name"]
        new_db_name = f"tenant_{new_safe}"
        src_db = self.client[old_db_name]
        tgt_db = self.client[new_db_name]

        # copy all collections except internal ones
        async for coll_name in src_db.list_collection_names():
            if coll_name.startswith("system.") or coll_name == "__tenant_meta":
                continue
            src_coll = src_db[coll_name]
            tgt_coll = tgt_db[coll_name]
            # copy docs in streaming fashion to avoid memory blowup
            async for doc in src_coll.find({}):
                doc.pop("_id", None)
                await tgt_coll.insert_one(doc)

        # update admin's org_name
        await master_db.update_admin(org["admin_id"], {"org_name": new_safe})
        # update org metadata
        await master_db.update_organization(org["_id"], {"name": new_safe, "db_name": new_db_name, "collection_prefix": f"org_{new_safe}"})

        if drop_old:
            await src_db.drop_collection("__tenant_meta")
            # drop all old collections properly (careful!)
            for coll_name in await src_db.list_collection_names():
                if not coll_name.startswith("system."):
                    await src_db.drop_collection(coll_name)
            # Optionally drop database (motor supports drop_database)
            await self.client.drop_database(old_db_name)

        return {"name": new_safe, "db_name": new_db_name, "admin_id": str(org["admin_id"])}

    async def delete_organization(self, org_name: str, requesting_admin: dict) -> dict:
        safe_name = make_safe_name(org_name)
        org = await master_db.find_organization_by_name(safe_name)
        if not org:
            raise ValueError("Organization not found")
        if str(org["admin_id"]) != str(requesting_admin["_id"]):
            raise PermissionError("Not authorized to delete this organization")

        # drop tenant DB
        tenant_db_name = org["db_name"]
        await self.client.drop_database(tenant_db_name)

        # delete admin and org metadata
        await master_db.delete_admin(org["admin_id"])
        await master_db.delete_organization(org["_id"])

        return {"detail": "Organization deleted successfully"}
