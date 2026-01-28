import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import sys
import os

# Add the parent directory to the path to import app modules
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.core.config import settings

async def update_hotels_with_images():
    # Connect to MongoDB
    client = AsyncIOMotorClient(settings.MONGODB_URL)
    db = client[settings.DB_NAME]
    
    # Hotel names and their corresponding image URLs
    hotel_images = {
        "Grand Plaza Hotel": "https://images.unsplash.com/photo-1566073771259-6a8506099945?w=800&h=600&fit=crop",
        "Seaside Resort & Spa": "https://images.unsplash.com/photo-1520250497591-112f2f40a3f4?w=800&h=600&fit=crop",
        "Mountain View Lodge": "https://images.unsplash.com/photo-1542314831-068cd1dbfeeb?w=800&h=600&fit=crop",
        "City Center Inn": "https://images.unsplash.com/photo-1551882547-ff40c63fe5fa?w=800&h=600&fit=crop",
        "Historic Boutique Hotel": "https://images.unsplash.com/photo-1564501049412-61c2a3083791?w=800&h=600&fit=crop",
        "Airport Express Hotel": "https://images.unsplash.com/photo-1455587734955-081b22074882?w=800&h=600&fit=crop",
        "Lakeside Retreat": "https://images.unsplash.com/photo-1571896349842-33c89424de2d?w=800&h=600&fit=crop",
        "Downtown Business Hotel": "https://images.unsplash.com/photo-1582719508461-905c673771fd?w=800&h=600&fit=crop",
        "Family Fun Resort": "https://images.unsplash.com/photo-1571003123894-1f0594d2b5d9?w=800&h=600&fit=crop",
        "Eco-Friendly Lodge": "https://images.unsplash.com/photo-1587061949409-02df41d5e562?w=800&h=600&fit=crop"
    }
    
    try:
        print("Updating hotels with images...")
        updated_count = 0
        
        for hotel_name, image_url in hotel_images.items():
            result = await db.hotels.update_one(
                {"name": hotel_name},
                {"$set": {"image_url": image_url}}
            )
            if result.modified_count > 0:
                updated_count += 1
                print(f"✓ Updated {hotel_name}")
        
        print(f"\nSuccessfully updated {updated_count} hotels with images!")
        
    except Exception as e:
        print(f"Error updating hotels: {e}")
    finally:
        client.close()

if __name__ == "__main__":
    print("Adding images to hotels...\n")
    asyncio.run(update_hotels_with_images())
    print("\nDone!")
