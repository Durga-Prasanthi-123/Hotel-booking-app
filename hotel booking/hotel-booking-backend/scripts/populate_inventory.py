"""
Script to populate sample room inventory data for hotels.
Generates inventory for the next 90 days with multiple room types.
"""
import asyncio
import sys
from pathlib import Path
from datetime import date, timedelta
import random

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.db.client import db
from app.models.room_inventory import RoomType

async def populate_inventory():
    """Generate room inventory for all hotels"""
    hotels_collection = db["hotels"]
    inventory_collection = db["room_inventory"]
    
    # Get all hotels
    hotels = await hotels_collection.find({}).to_list(length=None)
    
    print(f"Found {len(hotels)} hotels")
    print("Generating inventory for next 90 days...")
    
    # Clear existing inventory (optional - comment out if you want to keep existing)
    # await inventory_collection.delete_many({})
    
    start_date = date.today()
    end_date = start_date + timedelta(days=90)
    
    total_records = 0
    
    for hotel in hotels:
        hotel_id = str(hotel["_id"])
        hotel_name = hotel.get("name", "Unknown")
        
        print(f"\nProcessing: {hotel_name}")
        
        # Generate inventory for each room type
        room_types = [
            (RoomType.STANDARD, 10, 2),      # 10 standard rooms, max 2 guests
            (RoomType.DELUXE, 5, 3),         # 5 deluxe rooms, max 3 guests
            (RoomType.SUITE, 3, 4),          # 3 suites, max 4 guests
            (RoomType.PRESIDENTIAL, 1, 6),   # 1 presidential suite, max 6 guests
        ]
        
        current_date = start_date
        while current_date < end_date:
            for room_type, total_rooms, max_guests in room_types:
                # Check if inventory already exists for this date/room type
                existing = await inventory_collection.find_one({
                    "hotel_id": hotel_id,
                    "date": current_date,
                    "room_type": room_type.value
                })
                
                if not existing:
                    # Random availability (70-100% of rooms available)
                    available_rooms = random.randint(
                        int(total_rooms * 0.7),
                        total_rooms
                    )
                    
                    # Price varies by room type and some randomness
                    base_price = hotel.get("price_per_night", 100)
                    price_multipliers = {
                        RoomType.STANDARD: 1.0,
                        RoomType.DELUXE: 1.5,
                        RoomType.SUITE: 2.5,
                        RoomType.PRESIDENTIAL: 5.0
                    }
                    
                    price = base_price * price_multipliers[room_type]
                    # Add some random variation (+/- 10%)
                    price = price * random.uniform(0.9, 1.1)
                    
                    inventory_doc = {
                        "hotel_id": hotel_id,
                        "room_type": room_type.value,
                        "date": current_date,
                        "total_rooms": total_rooms,
                        "available_rooms": available_rooms,
                        "price": round(price, 2),
                        "max_guests": max_guests
                    }
                    
                    await inventory_collection.insert_one(inventory_doc)
                    total_records += 1
            
            current_date += timedelta(days=1)
        
        print(f"  Generated inventory for {hotel_name}")
    
    print(f"\n✅ Inventory population complete!")
    print(f"   Total records created: {total_records}")
    print(f"   Date range: {start_date} to {end_date}")
    
    # Show sample inventory
    sample = await inventory_collection.find_one({})
    if sample:
        print("\nSample inventory record:")
        print(f"  Hotel ID: {sample.get('hotel_id')}")
        print(f"  Room Type: {sample.get('room_type')}")
        print(f"  Date: {sample.get('date')}")
        print(f"  Total Rooms: {sample.get('total_rooms')}")
        print(f"  Available: {sample.get('available_rooms')}")
        print(f"  Price: ${sample.get('price')}")
        print(f"  Max Guests: {sample.get('max_guests')}")

if __name__ == "__main__":
    asyncio.run(populate_inventory())
