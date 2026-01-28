import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv
import os

load_dotenv()

async def show_complete_summary():
    """Show complete hotel database summary"""
    client = AsyncIOMotorClient(os.getenv("MONGODB_URL"))
    db = client[os.getenv("DB_NAME")]
    
    total_count = await db.hotels.count_documents({})
    
    print("=" * 80)
    print("COMPLETE HOTEL DATABASE SUMMARY")
    print("=" * 80)
    print(f"\nTotal Hotels in Database: {total_count}")
    print("\n" + "-" * 80)
    print("HOTELS BY CITY")
    print("-" * 80)
    
    # Get hotels grouped by location
    pipeline = [
        {"$group": {"_id": "$location", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}}
    ]
    
    city_counts = {}
    async for result in db.hotels.aggregate(pipeline):
        city = result["_id"]
        count = result["count"]
        city_counts[city] = count
        print(f"  {city}: {count} hotels")
    
    print("\n" + "-" * 80)
    print("HYDERABAD HOTELS BY PRICE RANGE")
    print("-" * 80)
    
    hyd_hotels = []
    async for hotel in db.hotels.find({"location": "Hyderabad"}).sort("price_per_night", -1):
        hyd_hotels.append((hotel["name"], hotel["price_per_night"]))
    
    luxury = [h for h in hyd_hotels if h[1] >= 200]
    upper_mid = [h for h in hyd_hotels if 150 <= h[1] < 200]
    mid_range = [h for h in hyd_hotels if 90 <= h[1] < 150]
    budget = [h for h in hyd_hotels if h[1] < 90]
    
    print(f"\nLuxury ($200+): {len(luxury)} hotels")
    print(f"Upper Mid-Range ($150-$199): {len(upper_mid)} hotels")
    print(f"Mid-Range ($90-$149): {len(mid_range)} hotels")
    print(f"Budget (Under $90): {len(budget)} hotels")
    
    print("\n" + "-" * 80)
    print("PRICE STATISTICS")
    print("-" * 80)
    
    if hyd_hotels:
        prices = [h[1] for h in hyd_hotels]
        print(f"\nHyderabad Hotels:")
        print(f"  Highest: ${max(prices)}/night")
        print(f"  Lowest: ${min(prices)}/night")
        print(f"  Average: ${sum(prices)/len(prices):.2f}/night")
    
    print("\n" + "=" * 80)
    print("DATABASE STATUS: READY")
    print("=" * 80)
    
    client.close()

if __name__ == "__main__":
    asyncio.run(show_complete_summary())
