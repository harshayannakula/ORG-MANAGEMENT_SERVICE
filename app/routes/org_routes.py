from fastapi import APIRouter, HTTPException, Depends
from app.models.schemas import OrgCreate, OrgGet, OrgUpdate, OrgDelete
from app.services.org_service import OrgService
from app.utils.auth import get_current_admin
from app.config import MONGO_URI

router = APIRouter(prefix="/org", tags=["org"])
_org_service = OrgService(mongo_uri=MONGO_URI)

@router.post("/create")
async def create_org(payload: OrgCreate):
    try:
        res = await _org_service.create_organization(payload.organization_name, payload.email, payload.password)
        return res
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/get")
async def get_org(organization_name: str):
    try:
        res = await _org_service.get_organization(organization_name)
        return res
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.put("/update")
async def update_org(payload: OrgUpdate, admin=Depends(get_current_admin)):
    try:
        res = await _org_service.update_organization_name(payload.organization_name, payload.new_organization_name, admin, drop_old=False)
        return res
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.delete("/delete")
async def delete_org(payload: OrgDelete, admin=Depends(get_current_admin)):
    try:
        res = await _org_service.delete_organization(payload.organization_name, admin)
        return res
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
