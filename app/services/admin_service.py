from app.database import master_db
from app.utils.hashing import verify_password
from app.utils.auth import create_access_token
from typing import Optional

class AdminService:
    def __init__(self):
        pass

    async def login(self, email: str, password: str) -> Optional[dict]:
        admin = await master_db.find_admin_by_email(email)
        if not admin:
            return None
        if not verify_password(password, admin["password"]):
            return None
        # fetch org id if available
        org_name = admin.get("org_name")
        org = await master_db.find_organization_by_name(org_name) if org_name else None
        org_id = str(org["_id"]) if org else None
        payload = {"admin_id": str(admin["_id"]), "org_id": org_id}
        token = create_access_token(payload)
        return {"access_token": token, "token_type": "bearer"}
