from fastapi import APIRouter, Depends
from typing import List
from app.schemas.booking_schema import BookingCreate, BookingResponse
from app.services.booking_service import create_booking, get_user_bookings
from app.api.deps import get_current_user
from app.models.user import User

router = APIRouter()

@router.post("/", response_model=BookingResponse)
async def book_hotel(
    booking_data: BookingCreate,
    current_user: User = Depends(get_current_user)
):
    return await create_booking(str(current_user["_id"]), booking_data)

@router.get("/", response_model=List[BookingResponse])
async def list_my_bookings(
    current_user: User = Depends(get_current_user)
):
    return await get_user_bookings(str(current_user["_id"]))
