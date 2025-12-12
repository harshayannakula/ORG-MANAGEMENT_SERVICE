from app.database.connection import get_master_db
from bson import ObjectId
from datetime import datetime

db = get_master_db()
orgs_coll = db["organizations"]
admins_coll = db["admins"]

# Organizations
async def insert_organization(doc: dict):
    now = datetime.utcnow()
    doc.setdefault("created_at", now)
    doc.setdefault("updated_at", now)
    res = await orgs_coll.insert_one(doc)
    return res.inserted_id

async def find_organization_by_name(name: str):
    return await orgs_coll.find_one({"name": name})

async def find_organization_by_id(org_id):
    if not ObjectId.is_valid(str(org_id)):
        return None
    return await orgs_coll.find_one({"_id": ObjectId(org_id)})

async def update_organization(org_id, update_doc: dict):
    if not ObjectId.is_valid(str(org_id)):
        raise ValueError("Invalid org_id")
    update_doc["updated_at"] = datetime.utcnow()
    return await orgs_coll.update_one({"_id": ObjectId(org_id)}, {"$set": update_doc})

async def delete_organization(org_id):
    if not ObjectId.is_valid(str(org_id)):
        raise ValueError("Invalid org_id")
    return await orgs_coll.delete_one({"_id": ObjectId(org_id)})

# Admins
async def insert_admin(doc: dict):
    res = await admins_coll.insert_one(doc)
    return res.inserted_id

async def find_admin_by_email(email: str):
    return await admins_coll.find_one({"email": email})

async def find_admin_by_id(admin_id):
    if not ObjectId.is_valid(str(admin_id)):
        return None
    return await admins_coll.find_one({"_id": ObjectId(admin_id)})

async def update_admin(admin_id, update_doc: dict):
    if not ObjectId.is_valid(str(admin_id)):
        raise ValueError("Invalid admin_id")
    return await admins_coll.update_one({"_id": ObjectId(admin_id)}, {"$set": update_doc})

async def delete_admin(admin_id):
    if not ObjectId.is_valid(str(admin_id)):
        raise ValueError("Invalid admin_id")
    return await admins_coll.delete_one({"_id": ObjectId(admin_id)})
