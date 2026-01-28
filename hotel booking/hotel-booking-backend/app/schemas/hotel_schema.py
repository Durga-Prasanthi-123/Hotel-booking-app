from pydantic import BaseModel
from typing import List, Optional

class HotelBase(BaseModel):
    name: str
    description: str
    location: str
    price_per_night: float
    amenities: List[str] = []
    image_url: Optional[str] = None

class HotelCreate(HotelBase):
    pass

class HotelResponse(HotelBase):
    id: str

    class Config:
        from_attributes = True
