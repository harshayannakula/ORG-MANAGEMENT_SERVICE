import time
import jwt
from typing import Optional
from fastapi import HTTPException, Header
from app.config import JWT_SECRET, JWT_ALGORITHM, JWT_EXPIRE_SECONDS
from app.database import master_db

def create_access_token(data: dict, expires_in: Optional[int] = None) -> str:
    payload = data.copy()
    payload["exp"] = int(time.time()) + (expires_in if expires_in else JWT_EXPIRE_SECONDS)
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

def decode_access_token(token: str) -> dict:
    try:
        return jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")

async def get_current_admin(authorization: Optional[str] = Header(None)):
    if not authorization:
        raise HTTPException(status_code=401, detail="Missing Authorization header")
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid Authorization header")
    token = authorization.split(" ", 1)[1]
    payload = decode_access_token(token)
    admin_id = payload.get("admin_id")
    if not admin_id:
        raise HTTPException(status_code=401, detail="Token missing admin_id")
    admin = await master_db.find_admin_by_id(admin_id)
    if not admin:
        raise HTTPException(status_code=401, detail="Admin not found")
    admin["_token_org_id"] = payload.get("org_id")
    return admin
