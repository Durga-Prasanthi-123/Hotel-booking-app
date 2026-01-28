import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

async def test_mongodb_connection():
    """Test MongoDB connection"""
    mongodb_url = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
    db_name = os.getenv("DB_NAME", "hotel_booking")
    
    print(f"Testing MongoDB connection...")
    print(f"MongoDB URL: {mongodb_url}")
    print(f"Database Name: {db_name}")
    print("-" * 50)
    
    try:
        # Create client
        client = AsyncIOMotorClient(mongodb_url)
        
        # Test connection
        await client.admin.command('ping')
        print("✅ MongoDB connection successful!")
        
        # Get database
        db = client[db_name]
        
        # List collections
        collections = await db.list_collection_names()
        print(f"\n📚 Collections in '{db_name}' database:")
        if collections:
            for collection in collections:
                count = await db[collection].count_documents({})
                print(f"  - {collection}: {count} documents")
        else:
            print("  No collections found (database is empty)")
        
        # Close connection
        client.close()
        print("\n✅ MongoDB is properly connected and ready to use!")
        
    except Exception as e:
        print(f"❌ MongoDB connection failed!")
        print(f"Error: {str(e)}")
        print("\nPossible solutions:")
        print("1. Make sure MongoDB service is running")
        print("2. Check if the MONGODB_URL in .env is correct")
        print("3. Verify MongoDB is listening on the correct port")
        return False
    
    return True

if __name__ == "__main__":
    asyncio.run(test_mongodb_connection())
