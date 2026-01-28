from app.db.client import db
from app.models.booking import Booking
from app.schemas.booking_schema import BookingCreate
from bson import ObjectId

async def create_booking(user_id: str, booking_data: BookingCreate):
    new_booking = Booking(
        user_id=user_id,
        **booking_data.model_dump()
    )
    result = await db.bookings.insert_one(new_booking.model_dump(by_alias=True, exclude={"id"}))
    return {**new_booking.model_dump(), "id": str(result.inserted_id)}

async def get_user_bookings(user_id: str):
    bookings = []
    cursor = db.bookings.find({"user_id": user_id})
    async for document in cursor:
        # Fetch hotel name for display
        hotel_id = document.get("hotel_id")
        hotel_name = "Unknown Hotel"
        
        if hotel_id:
            try:
                # Try to convert to ObjectId if it's a valid ObjectId string
                if ObjectId.is_valid(hotel_id):
                    hotel = await db.hotels.find_one({"_id": ObjectId(hotel_id)})
                else:
                    # If not an ObjectId, try to find by string id
                    hotel = await db.hotels.find_one({"id": hotel_id})
                
                if hotel:
                    hotel_name = hotel.get("name", "Unknown Hotel")
            except Exception as e:
                print(f"Error fetching hotel: {e}")
        
        bookings.append({
            **document, 
            "id": str(document["_id"]),
            "hotel_name": hotel_name
        })
    return bookings

async def cancel_booking(booking_id: str, user_id: str, reason: str):
    # Verify booking exists and belongs to user
    booking = await db.bookings.find_one({"_id": ObjectId(booking_id), "user_id": user_id})
    if not booking:
        return None
    
    # Update status
    await db.bookings.update_one(
        {"_id": ObjectId(booking_id)},
        {"$set": {"status": "cancelled", "cancellation_reason": reason}}
    )
    
    # Return updated booking
    updated_booking = await db.bookings.find_one({"_id": ObjectId(booking_id)})
    updated_booking["id"] = str(updated_booking["_id"])
    return updated_booking
