"""
MongoDB Database Configuration with Beanie ODM
"""
import os
from beanie import init_beanie
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv
from db_models import User, ImpactRecord, CommittedAction

load_dotenv()

class Database:
    client: AsyncIOMotorClient = None

database = Database()

async def get_database() -> AsyncIOMotorClient:
    return database.client

async def connect_to_mongo():
    """Create database connection with error handling"""
    try:
        mongo_uri = os.getenv("MONGODB_URI", "mongodb://localhost:27017/impact_tracker")
        print(f"[DB] Connecting to MongoDB at: {mongo_uri}")
        
        database.client = AsyncIOMotorClient(mongo_uri)
        
        # Test the connection
        await database.client.admin.command('ping')
        
        # Initialize Beanie with document models
        await init_beanie(
            database=database.client.impact_tracker,
            document_models=[User, ImpactRecord, CommittedAction]
        )
        print(f"✅ Connected to MongoDB successfully")
    except Exception as e:
        print(f"❌ MongoDB connection failed: {e}")
        database.client = None
        # Don't raise here - let the app start but handle DB unavailability gracefully

async def close_mongo_connection():
    """Close database connection"""
    database.client.close()
    print("❌ Disconnected from MongoDB")