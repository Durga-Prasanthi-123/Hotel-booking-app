import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime, timezone
import sys
import os

# Add the parent directory to the path to import app modules
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.core.config import settings

async def add_sample_hotels():
    # Connect to MongoDB
    client = AsyncIOMotorClient(settings.MONGODB_URL)
    db = client[settings.DB_NAME]
    
    # Sample hotels data
    hotels = [
        {
            "name": "Grand Plaza Hotel",
            "description": "Luxury 5-star hotel in the heart of the city with stunning views and world-class amenities. Perfect for business and leisure travelers.",
            "location": "New York, USA",
            "price_per_night": 299.99,
            "amenities": ["WiFi", "Pool", "Gym", "Restaurant", "Spa", "Room Service", "Parking"],
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc)
        },
        {
            "name": "Seaside Resort & Spa",
            "description": "Beautiful beachfront resort with private beach access, multiple pools, and exceptional dining options.",
            "location": "Miami, USA",
            "price_per_night": 349.99,
            "amenities": ["WiFi", "Beach Access", "Pool", "Spa", "Restaurant", "Bar", "Water Sports"],
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc)
        },
        {
            "name": "Mountain View Lodge",
            "description": "Cozy mountain retreat with breathtaking views, perfect for nature lovers and adventure seekers.",
            "location": "Aspen, Colorado",
            "price_per_night": 199.99,
            "amenities": ["WiFi", "Fireplace", "Hiking Trails", "Restaurant", "Ski Storage", "Hot Tub"],
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc)
        },
        {
            "name": "City Center Inn",
            "description": "Modern and affordable hotel in downtown area, close to shopping, dining, and entertainment.",
            "location": "Chicago, USA",
            "price_per_night": 129.99,
            "amenities": ["WiFi", "Breakfast", "Gym", "Business Center", "Parking"],
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc)
        },
        {
            "name": "Historic Boutique Hotel",
            "description": "Charming boutique hotel in a restored historic building with unique character and personalized service.",
            "location": "Boston, USA",
            "price_per_night": 249.99,
            "amenities": ["WiFi", "Restaurant", "Bar", "Concierge", "Room Service"],
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc)
        },
        {
            "name": "Airport Express Hotel",
            "description": "Convenient hotel near the airport with free shuttle service, ideal for travelers with early flights.",
            "location": "Los Angeles, USA",
            "price_per_night": 99.99,
            "amenities": ["WiFi", "Airport Shuttle", "Breakfast", "Gym", "24/7 Front Desk"],
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc)
        },
        {
            "name": "Lakeside Retreat",
            "description": "Peaceful lakeside hotel with stunning water views, perfect for a relaxing getaway.",
            "location": "Lake Tahoe, California",
            "price_per_night": 279.99,
            "amenities": ["WiFi", "Lake Access", "Kayaking", "Restaurant", "Spa", "Fireplace"],
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc)
        },
        {
            "name": "Downtown Business Hotel",
            "description": "Professional hotel catering to business travelers with meeting rooms and high-speed internet.",
            "location": "San Francisco, USA",
            "price_per_night": 219.99,
            "amenities": ["WiFi", "Business Center", "Meeting Rooms", "Gym", "Restaurant", "Parking"],
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc)
        },
        {
            "name": "Family Fun Resort",
            "description": "Family-friendly resort with kids' club, water park, and entertainment for all ages.",
            "location": "Orlando, Florida",
            "price_per_night": 189.99,
            "amenities": ["WiFi", "Water Park", "Kids Club", "Pool", "Restaurant", "Game Room", "Playground"],
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc)
        },
        {
            "name": "Eco-Friendly Lodge",
            "description": "Sustainable eco-lodge with solar power, organic dining, and nature conservation programs.",
            "location": "Portland, Oregon",
            "price_per_night": 159.99,
            "amenities": ["WiFi", "Organic Restaurant", "Hiking Trails", "Bike Rentals", "Garden"],
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc)
        }
    ]
    
    try:
        # Clear existing hotels (optional)
        print("Clearing existing hotels...")
        await db.hotels.delete_many({})
        
        # Insert sample hotels
        print(f"Adding {len(hotels)} sample hotels...")
        result = await db.hotels.insert_many(hotels)
        print(f"Successfully added {len(result.inserted_ids)} hotels!")
        
        # Display added hotels
        print("\nAdded hotels:")
        for i, hotel in enumerate(hotels, 1):
            print(f"{i}. {hotel['name']} - ${hotel['price_per_night']}/night - {hotel['location']}")
        
    except Exception as e:
        print(f"Error adding hotels: {e}")
    finally:
        client.close()

if __name__ == "__main__":
    print("Adding sample hotels to the database...\n")
    asyncio.run(add_sample_hotels())
    print("\nDone!")
