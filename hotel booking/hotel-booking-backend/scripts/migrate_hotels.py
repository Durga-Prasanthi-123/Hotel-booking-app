"""
Migration script to add new fields to existing hotel documents.
Adds: location_coords, rating, review_count, booking_count, image_urls
"""
import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.db.client import db

# Manual mapping of cities to coordinates (expand as needed)
CITY_COORDINATES = {
    "Mumbai": {"lat": 19.0760, "lng": 72.8777},
    "Delhi": {"lat": 28.7041, "lng": 77.1025},
    "Bangalore": {"lat": 12.9716, "lng": 77.5946},
    "Hyderabad": {"lat": 17.3850, "lng": 78.4867},
    "Chennai": {"lat": 13.0827, "lng": 80.2707},
    "Kolkata": {"lat": 22.5726, "lng": 88.3639},
    "Pune": {"lat": 18.5204, "lng": 73.8567},
    "Ahmedabad": {"lat": 23.0225, "lng": 72.5714},
    "Jaipur": {"lat": 26.9124, "lng": 75.7873},
    "Goa": {"lat": 15.2993, "lng": 74.1240},
}

async def migrate_hotels():
    """Add new fields to existing hotel documents"""
    hotels_collection = db["hotels"]
    
    # Get all hotels
    hotels = await hotels_collection.find({}).to_list(length=None)
    
    print(f"Found {len(hotels)} hotels to migrate")
    
    updated_count = 0
    for hotel in hotels:
        hotel_id = hotel["_id"]
        location = hotel.get("location", "")
        
        # Prepare update fields
        update_fields = {}
        
        # Add location_coords if not present
        if "location_coords" not in hotel:
            # Try to find coordinates from our mapping
            coords = None
            for city, coord in CITY_COORDINATES.items():
                if city.lower() in location.lower():
                    coords = coord
                    break
            
            if coords:
                update_fields["location_coords"] = coords
                print(f"  Added coordinates for {hotel.get('name')}: {coords}")
        
        # Add rating if not present
        if "rating" not in hotel:
            update_fields["rating"] = 0.0
        
        # Add review_count if not present
        if "review_count" not in hotel:
            update_fields["review_count"] = 0
        
        # Add booking_count if not present
        if "booking_count" not in hotel:
            update_fields["booking_count"] = 0
        
        # Add image_urls if not present
        if "image_urls" not in hotel:
            # If there's an image_url, add it to image_urls array
            if hotel.get("image_url"):
                update_fields["image_urls"] = [hotel["image_url"]]
            else:
                update_fields["image_urls"] = []
        
        # Update the document if there are fields to update
        if update_fields:
            await hotels_collection.update_one(
                {"_id": hotel_id},
                {"$set": update_fields}
            )
            updated_count += 1
    
    print(f"\nMigration complete! Updated {updated_count} hotels")
    
    # Show sample of updated hotel
    sample = await hotels_collection.find_one({})
    if sample:
        print("\nSample hotel after migration:")
        print(f"  Name: {sample.get('name')}")
        print(f"  Location: {sample.get('location')}")
        print(f"  Coordinates: {sample.get('location_coords')}")
        print(f"  Rating: {sample.get('rating')}")
        print(f"  Review Count: {sample.get('review_count')}")
        print(f"  Booking Count: {sample.get('booking_count')}")
        print(f"  Image URLs: {len(sample.get('image_urls', []))} images")

if __name__ == "__main__":
    asyncio.run(migrate_hotels())
