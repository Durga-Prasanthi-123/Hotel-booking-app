import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv
import os

load_dotenv()

async def check_mongodb_status():
    """Check MongoDB status and collections"""
    mongodb_url = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
    db_name = os.getenv("DB_NAME", "hotel_booking")
    
    print("=" * 60)
    print("MongoDB Connection Status")
    print("=" * 60)
    print(f"MongoDB URL: {mongodb_url}")
    print(f"Database: {db_name}")
    print("-" * 60)
    
    try:
        client = AsyncIOMotorClient(mongodb_url)
        await client.admin.command('ping')
        print("Status: CONNECTED")
        
        db = client[db_name]
        collections = await db.list_collection_names()
        
        print("\nCollections:")
        for collection in collections:
            count = await db[collection].count_documents({})
            print(f"  - {collection}: {count} documents")
        
        # Show some sample data from each collection
        for collection in collections:
            print(f"\nSample data from '{collection}':")
            cursor = db[collection].find().limit(1)
            async for doc in cursor:
                # Remove _id for cleaner output
                if '_id' in doc:
                    doc.pop('_id')
                print(f"  {doc}")
        
        client.close()
        print("\n" + "=" * 60)
        print("MongoDB is properly connected and working!")
        print("=" * 60)
        
    except Exception as e:
        print(f"Status: FAILED")
        print(f"Error: {str(e)}")

if __name__ == "__main__":
    asyncio.run(check_mongodb_status())
