from app.db.client import db

async def create_indexes():
    # User indexes
    await db.users.create_index("email", unique=True)
    await db.users.create_index("username", unique=True)
    
    # Hotel search indexes
    # Text index for name and description search
    await db.hotels.create_index([
        ("name", "text"),
        ("description", "text")
    ])
    
    # Geospatial index for location-based search
    await db.hotels.create_index([("location_coords", "2dsphere")])
    
    # Compound indexes for filtering and sorting
    await db.hotels.create_index([
        ("price_per_night", 1),
        ("rating", -1)
    ])
    
    # Index for popularity sorting
    await db.hotels.create_index([("booking_count", -1)])
    
    # Index for rating filtering
    await db.hotels.create_index([("rating", -1)])
    
    # Room inventory indexes
    await db.room_inventory.create_index([
        ("hotel_id", 1),
        ("date", 1),
        ("room_type", 1)
    ])
    
    await db.room_inventory.create_index([
        ("hotel_id", 1),
        ("date", 1),
        ("available_rooms", 1)
    ])
