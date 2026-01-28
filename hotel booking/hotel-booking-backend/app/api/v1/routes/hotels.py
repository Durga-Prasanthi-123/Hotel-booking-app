from fastapi import APIRouter, Depends
from typing import List
from app.schemas.hotel_schema import HotelCreate, HotelResponse
from app.services.hotel_service import create_hotel, get_hotels
# from app.api.deps import get_current_user # Uncomment if auth required for creating hotels

router = APIRouter()

@router.post("/", response_model=HotelResponse)
async def create_new_hotel(hotel_data: HotelCreate):
    # In a real app, restrict this to admins
    return await create_hotel(hotel_data)

from typing import Optional

@router.get("/", response_model=List[HotelResponse])
async def list_hotels(location: Optional[str] = None):
    return await get_hotels(location)
