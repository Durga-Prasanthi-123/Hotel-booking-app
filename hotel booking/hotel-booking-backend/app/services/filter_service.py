from typing import Optional, List, Dict, Tuple, Any

class FilterService:
    """Service for building MongoDB queries based on filter criteria"""
    
    def build_query(
        self,
        location: Optional[str] = None,
        coordinates: Optional[Tuple[float, float]] = None,
        radius_km: float = 50,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None,
        amenities: Optional[List[str]] = None,
        min_rating: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Build MongoDB query based on filter criteria.
        
        Args:
            location: City name for text search
            coordinates: (lat, lng) tuple for geospatial search
            radius_km: Search radius in kilometers
            min_price: Minimum price filter
            max_price: Maximum price filter
            amenities: List of required amenities
            min_rating: Minimum rating filter
            
        Returns:
            MongoDB query dictionary
        """
        query = {}
        
        # Location-based filtering
        if coordinates:
            # Geospatial query using 2dsphere index
            lat, lng = coordinates
            query["location_coords"] = {
                "$near": {
                    "$geometry": {
                        "type": "Point",
                        "coordinates": [lng, lat]  # MongoDB uses [lng, lat] order
                    },
                    "$maxDistance": radius_km * 1000  # Convert km to meters
                }
            }
        elif location:
            # Text search on location field
            query["location"] = {"$regex": location, "$options": "i"}
        
        # Price range filtering
        if min_price is not None or max_price is not None:
            price_query = {}
            if min_price is not None:
                price_query["$gte"] = min_price
            if max_price is not None:
                price_query["$lte"] = max_price
            query["price_per_night"] = price_query
        
        # Amenities filtering (must have ALL selected amenities)
        if amenities and len(amenities) > 0:
            query["amenities"] = {"$all": amenities}
        
        # Rating filtering
        if min_rating is not None:
            query["rating"] = {"$gte": min_rating}
        
        return query
    
    def build_sort_criteria(self, sort_by: str) -> List[Tuple[str, int]]:
        """
        Build MongoDB sort criteria based on sort option.
        
        Args:
            sort_by: Sort option string
            
        Returns:
            List of (field, direction) tuples for MongoDB sort
        """
        sort_options = {
            "price_asc": [("price_per_night", 1)],
            "price_desc": [("price_per_night", -1)],
            "rating_desc": [("rating", -1), ("review_count", -1)],
            "popularity_desc": [("booking_count", -1)]
        }
        
        return sort_options.get(sort_by, [("price_per_night", 1)])

# Singleton instance
filter_service = FilterService()
