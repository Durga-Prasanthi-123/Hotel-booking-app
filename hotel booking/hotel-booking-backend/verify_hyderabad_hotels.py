import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv
import os

load_dotenv()

async def verify_hotels():
    """Verify hotels added to database"""
    client = AsyncIOMotorClient(os.getenv("MONGODB_URL"))
    db = client[os.getenv("DB_NAME")]
    
    total_count = await db.hotels.count_documents({})
    hyderabad_count = await db.hotels.count_documents({"location": "Hyderabad"})
    
    print("=" * 80)
    print("HOTEL DATABASE VERIFICATION")
    print("=" * 80)
    print(f"Total hotels in database: {total_count}")
    print(f"Hyderabad hotels: {hyderabad_count}")
    print("\n" + "-" * 80)
    print("HYDERABAD HOTELS (Sorted by Price)")
    print("-" * 80)
    
    # Group by price category
    luxury = []
    upper_mid = []
    mid_range = []
    budget = []
    
    async for hotel in db.hotels.find({"location": "Hyderabad"}).sort("price_per_night", -1):
        price = hotel["price_per_night"]
        name = hotel["name"]
        
        if price >= 200:
            luxury.append((name, price))
        elif price >= 150:
            upper_mid.append((name, price))
        elif price >= 90:
            mid_range.append((name, price))
        else:
            budget.append((name, price))
    
    if luxury:
        print("\nLUXURY HOTELS ($200+/night):")
        for name, price in luxury:
            print(f"  - {name}: ${price:.2f}/night")
    
    if upper_mid:
        print("\nUPPER MID-RANGE HOTELS ($150-$199/night):")
        for name, price in upper_mid:
            print(f"  - {name}: ${price:.2f}/night")
    
    if mid_range:
        print("\nMID-RANGE HOTELS ($90-$149/night):")
        for name, price in mid_range:
            print(f"  - {name}: ${price:.2f}/night")
    
    if budget:
        print("\nBUDGET-FRIENDLY HOTELS (Under $90/night):")
        for name, price in budget:
            print(f"  - {name}: ${price:.2f}/night")
    
    print("\n" + "=" * 80)
    print(f"Successfully verified {hyderabad_count} Hyderabad hotels!")
    print("=" * 80)
    
    client.close()

if __name__ == "__main__":
    asyncio.run(verify_hotels())
