from fastapi import APIRouter, Depends, BackgroundTasks
from typing import List
from app.schemas.booking_schema import BookingCreate, BookingResponse
from app.services.booking_service import create_booking, get_user_bookings
from app.services.notification_service import notification_service
from app.api.deps import get_current_user
from app.models.user import User
from app.db.client import db
from bson import ObjectId

router = APIRouter()

@router.post("/", response_model=BookingResponse)
async def book_hotel(
    booking_data: BookingCreate,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user)
):
    booking = await create_booking(str(current_user["_id"]), booking_data)
    
    # Fetch hotel details for notification
    try:
        hotel = await db.hotels.find_one({"_id": ObjectId(booking_data.hotel_id)})
        if hotel:
            booking['hotel_name'] = hotel.get('name')
            booking['location'] = hotel.get('location')
    except Exception as e:
        print(f"Error fetching hotel for notification: {e}")

    # Send Notifications in background
    if booking.get('guest_email'):
        background_tasks.add_task(
            notification_service.send_booking_email, 
            booking['guest_email'], 
            booking
        )
    
    if booking.get('guest_phone'):
        background_tasks.add_task(
            notification_service.send_booking_sms, 
            booking['guest_phone'], 
            booking
        )

    return booking

@router.get("/", response_model=List[BookingResponse])
async def list_my_bookings(
    current_user: User = Depends(get_current_user)
):
    return await get_user_bookings(str(current_user["_id"]))

from app.schemas.booking_schema import BookingCancelRequest
from fastapi import HTTPException
from app.services.booking_service import cancel_booking

@router.put("/{booking_id}/cancel", response_model=BookingResponse)
async def cancel_user_booking(
    booking_id: str,
    cancel_data: BookingCancelRequest,
    current_user: User = Depends(get_current_user)
):
    booking = await cancel_booking(booking_id, str(current_user["_id"]), cancel_data.reason)
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found or not authorized")
    return booking
