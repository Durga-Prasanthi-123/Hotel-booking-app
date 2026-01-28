from fastapi import APIRouter, Query, HTTPException
from typing import Optional, List
from datetime import date

from app.services.search_service import search_service
from app.schemas.search_schema import SearchResult, LocationSuggestion

router = APIRouter(prefix="/hotels", tags=["search"])

@router.get("/search", response_model=SearchResult)
async def search_hotels(
    location: Optional[str] = Query(None, description="City name for text search"),
    lat: Optional[float] = Query(None, ge=-90, le=90, description="Latitude for geo search"),
    lng: Optional[float] = Query(None, ge=-180, le=180, description="Longitude for geo search"),
    radius_km: float = Query(50, gt=0, description="Search radius in kilometers"),
    min_price: Optional[float] = Query(None, ge=0, description="Minimum price per night"),
    max_price: Optional[float] = Query(None, ge=0, description="Maximum price per night"),
    amenities: Optional[str] = Query(None, description="Comma-separated list of amenities"),
    min_rating: Optional[float] = Query(None, ge=0, le=5, description="Minimum rating"),
    check_in: Optional[date] = Query(None, description="Check-in date (ISO format)"),
    check_out: Optional[date] = Query(None, description="Check-out date (ISO format)"),
    guests: int = Query(1, ge=1, description="Number of guests"),
    sort_by: str = Query(
        "price_asc",
        description="Sort option: price_asc, price_desc, rating_desc, popularity_desc"
    ),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page")
):
    """
    Search for hotels with multiple filter criteria.
    
    Supports:
    - Location-based search (text or coordinates)
    - Price range filtering
    - Amenity filtering
    - Rating filtering
    - Date-based availability checking
    - Multiple sorting options
    - Pagination
    """
    try:
        # Validate date range
        if check_in and check_out:
            if check_out <= check_in:
                raise HTTPException(
                    status_code=400,
                    detail="Check-out date must be after check-in date"
                )
        
        # Validate price range
        if min_price is not None and max_price is not None:
            if max_price < min_price:
                raise HTTPException(
                    status_code=400,
                    detail="Maximum price must be greater than or equal to minimum price"
                )
        
        # Parse amenities
        amenities_list = None
        if amenities:
            amenities_list = [a.strip() for a in amenities.split(",") if a.strip()]
        
        # Build coordinates tuple if provided
        coordinates = None
        if lat is not None and lng is not None:
            coordinates = (lat, lng)
        
        # Validate sort option
        valid_sort_options = ["price_asc", "price_desc", "rating_desc", "popularity_desc"]
        if sort_by not in valid_sort_options:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid sort option. Must be one of: {', '.join(valid_sort_options)}"
            )
        
        # Execute search
        result = await search_service.search_hotels(
            location=location,
            coordinates=coordinates,
            radius_km=radius_km,
            min_price=min_price,
            max_price=max_price,
            amenities=amenities_list,
            min_rating=min_rating,
            check_in=check_in,
            check_out=check_out,
            guests=guests,
            sort_by=sort_by,
            page=page,
            page_size=page_size
        )
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Search failed: {str(e)}"
        )

@router.get("/locations/suggest", response_model=List[LocationSuggestion])
async def get_location_suggestions(
    q: str = Query(..., min_length=2, description="Search query (minimum 2 characters)"),
    limit: int = Query(10, ge=1, le=50, description="Maximum number of suggestions")
):
    """
    Get location autocomplete suggestions.
    
    Returns a list of cities with hotel counts.
    """
    try:
        suggestions = await search_service.get_location_suggestions(q, limit)
        return suggestions
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get suggestions: {str(e)}"
        )
