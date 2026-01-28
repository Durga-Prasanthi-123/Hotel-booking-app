from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any, Tuple
from datetime import date

class LocationSuggestion(BaseModel):
    city: str
    country: str
    hotel_count: int

class SearchParams(BaseModel):
    location: Optional[str] = None
    lat: Optional[float] = Field(None, ge=-90, le=90)
    lng: Optional[float] = Field(None, ge=-180, le=180)
    radius_km: float = Field(default=50, gt=0)
    min_price: Optional[float] = Field(None, ge=0)
    max_price: Optional[float] = Field(None, ge=0)
    amenities: Optional[List[str]] = None
    min_rating: Optional[float] = Field(None, ge=0, le=5)
    check_in: Optional[date] = None
    check_out: Optional[date] = None
    guests: int = Field(default=1, ge=1)
    sort_by: str = Field(default="price_asc")
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)

class SearchResult(BaseModel):
    hotels: List[Dict[str, Any]]
    total_count: int
    page: int
    page_size: int
    total_pages: int
    filters_applied: Dict[str, Any]
