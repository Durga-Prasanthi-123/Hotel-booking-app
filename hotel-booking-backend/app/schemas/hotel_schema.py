from pydantic import BaseModel
from typing import List, Optional

class HotelBase(BaseModel):
    name: str
    description: Optional[str] = ""
    location: str
    area: Optional[str] = None
    address: Optional[str] = None
    phone: Optional[str] = None
    price_per_night: float
    amenities: List[str] = []
    rating: Optional[float] = None
    star_category: Optional[str] = None
    image_url: Optional[str] = None
    images: List[str] = []
    source: Optional[str] = None

class HotelCreate(HotelBase):
    pass

class HotelResponse(HotelBase):
    id: str

    class Config:
        from_attributes = True
