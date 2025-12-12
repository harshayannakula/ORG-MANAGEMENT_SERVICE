import os
from dotenv import load_dotenv

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
MASTER_DB_NAME = os.getenv("MASTER_DB_NAME", "master_db")
JWT_SECRET = os.getenv("JWT_SECRET", "replace_with_a_strong_secret_value")
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
JWT_EXPIRE_SECONDS = int(os.getenv("JWT_EXPIRE_SECONDS", 86400))
TENANCY_MODE = os.getenv("TENANCY_MODE", "per_database")  # options: per_database / per_collection
