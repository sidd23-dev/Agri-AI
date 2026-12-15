import os
from pathlib import Path

from pymongo import MongoClient
from dotenv import load_dotenv


# Project root
BASE_DIR = Path(__file__).resolve().parent.parent

# Load .env
env_file = BASE_DIR / ".env"
load_dotenv(env_file)


# MongoDB settings
MONGO_URI = os.getenv("MONGO_URI")
MONGO_DB_NAME = os.getenv("MONGO_DB_NAME")


print("MongoDB .env path:", env_file)
print("MongoDB URI loaded:", bool(MONGO_URI))
print("MongoDB database:", MONGO_DB_NAME)


# MongoDB connection
client = MongoClient(MONGO_URI, connect=False)

db = client[MONGO_DB_NAME]

users_collection = db["users"]