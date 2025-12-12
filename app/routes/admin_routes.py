from fastapi import APIRouter, HTTPException
from app.models.schemas import AdminLogin
from app.services.admin_service import AdminService

router = APIRouter(prefix="/admin", tags=["admin"])
_admin_service = AdminService()

@router.post("/login")
async def login(payload: AdminLogin):
    res = await _admin_service.login(payload.email, payload.password)
    if not res:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    return res
