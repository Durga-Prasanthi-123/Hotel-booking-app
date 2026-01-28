from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime, timezone

class LocationCoordinates(BaseModel):
    lat: float = Field(..., ge=-90, le=90)
    lng: float = Field(..., ge=-180, le=180)

class Hotel(BaseModel):
    id: Optional[str] = Field(None, alias="_id")
    name: str = Field(..., min_length=1, max_length=200)
    description: str = Field(..., min_length=10, max_length=2000)
    location: str  # City name
    location_coords: Optional[LocationCoordinates] = None  # For geo queries
    price_per_night: float = Field(..., gt=0)
    amenities: List[str] = []
    rating: float = Field(default=0.0, ge=0, le=5)
    review_count: int = Field(default=0, ge=0)
    booking_count: int = Field(default=0, ge=0)  # For popularity sorting
    image_url: Optional[str] = None
    image_urls: List[str] = []  # Multiple images
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    class Config:
        populate_by_name = True
