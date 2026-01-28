from pydantic import BaseModel, Field
from typing import Optional
from datetime import date
from enum import Enum

class RoomType(str, Enum):
    STANDARD = "standard"
    DELUXE = "deluxe"
    SUITE = "suite"
    PRESIDENTIAL = "presidential"

class RoomInventory(BaseModel):
    id: Optional[str] = Field(None, alias="_id")
    hotel_id: str
    room_type: RoomType
    date: date
    total_rooms: int = Field(..., ge=0)
    available_rooms: int = Field(..., ge=0)
    price: float = Field(..., gt=0)
    max_guests: int = Field(default=2, ge=1)
    
    class Config:
        populate_by_name = True
