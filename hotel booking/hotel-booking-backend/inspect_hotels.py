import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv
import os
import json

load_dotenv()

async def inspect_hotels_collection():
    """Inspect hotels collection structure"""
    mongodb_url = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
    db_name = os.getenv("DB_NAME", "hotel_booking")
    
    print("Inspecting Hotels Collection")
    print("=" * 80)
    
    try:
        client = AsyncIOMotorClient(mongodb_url)
        db = client[db_name]
        
        # Check if hotels collection exists
        collections = await db.list_collection_names()
        print(f"Available collections: {collections}")
        
        if 'hotels' in collections:
            count = await db.hotels.count_documents({})
            print(f"\nTotal hotels in database: {count}")
            
            if count > 0:
                # Get one sample hotel document
                print("\nSample hotel document:")
                print("-" * 80)
                sample = await db.hotels.find_one()
                if sample:
                    # Pretty print the document
                    sample['_id'] = str(sample['_id'])
                    print(json.dumps(sample, indent=2, default=str))
            else:
                print("\nNo hotels found in the database!")
                print("You may need to run the script to add sample hotels.")
        else:
            print("\n'hotels' collection does not exist!")
            print("You need to add hotels to the database first.")
        
        client.close()
        
    except Exception as e:
        print(f"Error: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(inspect_hotels_collection())
