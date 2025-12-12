from app.database.connection import get_client, get_master_db
import asyncio
from pymongo import ASCENDING

async def ensure_indexes():
    master_db = get_master_db()
    # unique index for organization name
    await master_db["organizations"].create_index([("name", ASCENDING)], unique=True)
    # unique index for admin email
    await master_db["admins"].create_index([("email", ASCENDING)], unique=True)

def run_startup_tasks():
    # motor's create_index is awaitable; use asyncio to run at startup
    loop = asyncio.get_event_loop()
    loop.run_until_complete(ensure_indexes())
