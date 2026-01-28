from typing import Optional, List, Tuple, Dict, Any
from datetime import date
import math

from app.db.client import db
from app.services.cache_service import cache_service
from app.services.filter_service import filter_service
from app.services.availability_service import availability_service
from app.schemas.search_schema import SearchResult, LocationSuggestion

class SearchService:
    """Main service for hotel search operations"""
    
    async def search_hotels(
        self,
        location: Optional[str] = None,
        coordinates: Optional[Tuple[float, float]] = None,
        radius_km: float = 50,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None,
        amenities: Optional[List[str]] = None,
        min_rating: Optional[float] = None,
        check_in: Optional[date] = None,
        check_out: Optional[date] = None,
        guests: int = 1,
        sort_by: str = "price_asc",
        page: int = 1,
        page_size: int = 20
    ) -> SearchResult:
        """
        Search for hotels with multiple filter criteria.
        
        Returns:
            SearchResult with hotels and metadata
        """
        # Generate cache key
        cache_key = cache_service.generate_cache_key(
            prefix="search",
            location=location,
            coordinates=coordinates,
            radius_km=radius_km,
            min_price=min_price,
            max_price=max_price,
            amenities=amenities,
            min_rating=min_rating,
            check_in=check_in,
            check_out=check_out,
            guests=guests,
            sort_by=sort_by,
            page=page,
            page_size=page_size
        )
        
        # Check cache first
        cached_result = await cache_service.get_search_results(cache_key)
        if cached_result:
            return SearchResult(**cached_result)
        
        # Build query
        query = filter_service.build_query(
            location=location,
            coordinates=coordinates,
            radius_km=radius_km,
            min_price=min_price,
            max_price=max_price,
            amenities=amenities,
            min_rating=min_rating
        )
        
        # Get database
        db = await self._get_db()
        hotels_collection = db["hotels"]
        
        # Get total count
        total_count = await hotels_collection.count_documents(query)
        
        # Build sort criteria
        sort_criteria = filter_service.build_sort_criteria(sort_by)
        
        # Calculate pagination
        skip = (page - 1) * page_size
        total_pages = math.ceil(total_count / page_size) if total_count > 0 else 0
        
        # Execute query with pagination
        cursor = hotels_collection.find(query).sort(sort_criteria).skip(skip).limit(page_size)
        hotels = await cursor.to_list(length=page_size)
        
        # Filter by availability if dates provided
        if check_in and check_out:
            hotel_ids = [str(hotel["_id"]) for hotel in hotels]
            available_hotel_ids = await availability_service.filter_available_hotels(
                hotel_ids, check_in, check_out, guests
            )
            
            # Filter hotels to only available ones
            hotels = [h for h in hotels if str(h["_id"]) in available_hotel_ids]
            total_count = len(hotels)
            total_pages = math.ceil(total_count / page_size) if total_count > 0 else 0
        
        # Convert ObjectId to string for JSON serialization
        for hotel in hotels:
            hotel["_id"] = str(hotel["_id"])
            # Add available_rooms field if dates provided
            if check_in and check_out:
                availability = await availability_service.check_availability(
                    hotel["_id"], check_in, check_out, guests
                )
                hotel["available_rooms"] = availability.available_rooms
        
        # Build result
        result = SearchResult(
            hotels=hotels,
            total_count=total_count,
            page=page,
            page_size=page_size,
            total_pages=total_pages,
            filters_applied={
                "location": location,
                "coordinates": coordinates,
                "price_range": {"min": min_price, "max": max_price},
                "amenities": amenities,
                "min_rating": min_rating,
                "dates": {"check_in": check_in, "check_out": check_out} if check_in and check_out else None
            }
        )
        
        # Cache the result (5 minutes for search, 2 minutes if availability checked)
        ttl = 120 if (check_in and check_out) else 300
        await cache_service.set_search_results(cache_key, result.dict(), ttl=ttl)
        
        return result
    
    async def get_location_suggestions(
        self,
        query: str,
        limit: int = 10
    ) -> List[LocationSuggestion]:
        """
        Get location autocomplete suggestions.
        
        Args:
            query: Partial location string (minimum 2 characters)
            limit: Maximum number of suggestions
            
        Returns:
            List of LocationSuggestion objects
        """
        if len(query) < 2:
            return []
        
        db = await self._get_db()
        hotels_collection = db["hotels"]
        
        # Aggregate to get unique locations with hotel counts
        pipeline = [
            {
                "$match": {
                    "location": {"$regex": query, "$options": "i"}
                }
            },
            {
                "$group": {
                    "_id": "$location",
                    "hotel_count": {"$sum": 1}
                }
            },
            {
                "$sort": {"hotel_count": -1}
            },
            {
                "$limit": limit
            }
        ]
        
        results = await hotels_collection.aggregate(pipeline).to_list(length=limit)
        
        suggestions = []
        for result in results:
            # For now, we'll use a simple format
            # In production, you'd want to parse city/country properly
            location_parts = result["_id"].split(",")
            city = location_parts[0].strip() if location_parts else result["_id"]
            country = location_parts[-1].strip() if len(location_parts) > 1 else "Unknown"
            
            suggestions.append(LocationSuggestion(
                city=city,
                country=country,
                hotel_count=result["hotel_count"]
            ))
        
        return suggestions

# Singleton instance
search_service = SearchService()
