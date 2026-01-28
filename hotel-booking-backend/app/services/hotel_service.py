from app.db.client import db
from app.models.hotel import Hotel
from app.schemas.hotel_schema import HotelCreate

async def create_hotel(hotel_data: HotelCreate):
    new_hotel = Hotel(**hotel_data.model_dump())
    result = await db.hotels.insert_one(new_hotel.model_dump(by_alias=True, exclude={"id"}))
    return {**new_hotel.model_dump(), "id": str(result.inserted_id)}

async def get_hotels(location: str = None):
    hotels = []
    query = {}
    if location:
        query["location"] = location
    cursor = db.hotels.find(query).sort("_id", -1)
    async for document in cursor:
        # Convert MongoDB document to response format
        # Use .get() with defaults to handle legacy documents
        hotel_dict = {
            "id": str(document["_id"]),
            **{k: v for k, v in document.items() if k != "_id"}
        }
        hotels.append(hotel_dict)
    return hotels

async def get_hotel(hotel_id: str):
    # Implementation for single hotel retrieval if needed
    pass
