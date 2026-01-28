from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime, timezone

class LocationCoordinates(BaseModel):
    lat: float = Field(..., ge=-90, le=90)
    lng: float = Field(..., ge=-180, le=180)

class Hotel(BaseModel):
    id: Optional[str] = Field(None, alias="_id")
    name: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = Field(default="", max_length=2000)
    location: str  # City name
    area: Optional[str] = None  # Locality/area within the city (e.g., "Gachibowli", "Hitech City")
    address: Optional[str] = None  # Full street address
    phone: Optional[str] = None  # Contact phone number
    location_coords: Optional[LocationCoordinates] = None  # For geo queries
    price_per_night: float = Field(..., gt=0)
    amenities: List[str] = []
    rating: float = Field(default=0.0, ge=0, le=5)
    star_category: Optional[str] = None  # Star rating (e.g., "3★", "5★")
    review_count: int = Field(default=0, ge=0)
    booking_count: int = Field(default=0, ge=0)  # For popularity sorting
    image_url: Optional[str] = None
    image_urls: List[str] = []  # Multiple images
    source: Optional[str] = None  # Data source identifier
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    class Config:
        populate_by_name = True
