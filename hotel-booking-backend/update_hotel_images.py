import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import sys
import os
import random

# Add the parent directory to the path to import app modules
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.core.config import settings

# Diverse image sets for hotels
CATEGORIES = {
    "bedroom": [
        "1611892440504-42a792e24d32", "1595526114035-0d45ed16cfbf", "1560448204-e02f11c3d0e2",
        "1590490360182-c33d57733427", "1505693416388-b0346efee535", "1566665797739-1674de7a421a",
        "1578683010236-d716f9a3f461", "1598928506311-c55ded91a20c", "1618773928121-c32242e63f39",
        "1540518614846-7eff4339f77d", "1596394516093-501ba68a0ba6", "1566192344-7f394627ec7c",
        "1512918766752-1590b51a09b9", "1592598566442-450a88ab623c"
    ],
    "pool": [
        "1566073771259-6a8506099945", "1584132967334-10e028bd69f7", "1520250497591-112f2f40a3f4",
        "1576013551627-0cc20b96c2a7", "1540541338287-41700207dee6", "1615874959474-460922e6242a",
        "1571896349842-33c89424de2d", "1496417263034-3864f02633c0"
    ],
    "lobby": [
        "1566665797739-1674de7a421a", "1551882547-ff43c61f3635", "1445019980597-93fa8acb246c",
        "1571896349842-33c89424de2d", "1522771739844-6a9f6d5f14af", "1582719508461-905c673771fd"
    ],
    "restaurant": [
        "1514362545857-3bc16c4c7d1b", "1550966841-3ee3ac3d1f02", "1559339352-11d035aa65de",
        "1554118811-1e0d58224f24", "1517248135467-4c7ed9d421bb", "1504674900247-0877df9cc836"
    ],
    "exterior": [
        "1542314831-068cd1dbfeeb", "1564501049412-61c2a3083791", "1455587734955-081b22074882",
        "1571003123894-1f0594d2b5d9", "1587061949409-02df41d5e562", "1566073771259-6a8506099945"
    ]
}

def get_random_images(seed_val, count=5):
    random.seed(seed_val)
    all_images = []
    
    # Pick one from each category first
    for cat in CATEGORIES:
        img_id = random.choice(CATEGORIES[cat])
        all_images.append(f"https://images.unsplash.com/photo-{img_id}?w=1200&q=80")
    
    # Fill remaining with random selections across all categories
    while len(all_images) < count:
        cat = random.choice(list(CATEGORIES.keys()))
        img_id = random.choice(CATEGORIES[cat])
        url = f"https://images.unsplash.com/photo-{img_id}?w=1200&q=80"
        if url not in all_images:
            all_images.append(url)
            
    random.shuffle(all_images)
    return all_images[:count]

async def update_all_hotels():
    # Connect to MongoDB
    client = AsyncIOMotorClient(settings.MONGODB_URL)
    db = client[settings.DB_NAME]
    
    try:
        print("Fetching all hotels...")
        hotels = await db.hotels.find().to_list(None)
        print(f"Found {len(hotels)} hotels. Updating with unique images...")
        
        updated_count = 0
        for i, hotel in enumerate(hotels):
            # Use hotel name + index as seed to ensure variety and stability
            seed_val = hotel.get('name', '') + str(i)
            images = get_random_images(seed_val, count=5)
            
            # Use the first image as the primary image_url
            main_image = images[0]
            
            result = await db.hotels.update_one(
                {"_id": hotel["_id"]},
                {"$set": {
                    "images": images,
                    "image_url": main_image
                }}
            )
            
            if result.modified_count > 0:
                updated_count += 1
                if updated_count % 10 == 0:
                    print(f"Progress: {updated_count}/{len(hotels)} updated...")

        print(f"\nSuccessfully updated {updated_count} hotels!")
        
    except Exception as e:
        print(f"Error updating hotels: {e}")
    finally:
        client.close()

if __name__ == "__main__":
    print("🚀 Starting bulk hotel image update...\n")
    asyncio.run(update_all_hotels())
    print("\n✅ All done!")
