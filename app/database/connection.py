from motor.motor_asyncio import AsyncIOMotorClient
from app.config import MONGO_URI, MASTER_DB_NAME

_client = AsyncIOMotorClient(MONGO_URI)
_master_db = _client[MASTER_DB_NAME]

def get_client():
    return _client

def get_master_db():
    return _master_db
