from typing import List, Optional
from datetime import date, timedelta
from app.db.client import db

class AvailabilityResult:
    def __init__(self, available: bool, available_rooms: int = 0):
        self.available = available
        self.available_rooms = available_rooms

class AvailabilityService:
    """Service for checking room availability"""
    
    async def check_availability(
        self,
        hotel_id: str,
        check_in: date,
        check_out: date,
        guests: int = 1
    ) -> AvailabilityResult:
        """
        Check if a hotel has available rooms for the given date range.
        
        Args:
            hotel_id: Hotel ID to check
            check_in: Check-in date
            check_out: Check-out date
            guests: Number of guests
            
        Returns:
            AvailabilityResult with availability status
        """
        try:
            # Generate list of dates in the range
            dates = []
            current_date = check_in
            while current_date < check_out:
                dates.append(current_date)
                current_date += timedelta(days=1)
            
            # Query inventory for all dates
            inventory_collection = db["room_inventory"]
            
            # Check if there's availability for all dates
            for check_date in dates:
                result = await inventory_collection.find_one({
                    "hotel_id": hotel_id,
                    "date": check_date,
                    "available_rooms": {"$gt": 0},
                    "max_guests": {"$gte": guests}
                })
                
                if not result:
                    return AvailabilityResult(available=False, available_rooms=0)
            
            # If we get here, rooms are available for all dates
            # Get minimum available rooms across the date range
            min_available = float('inf')
            for check_date in dates:
                result = await inventory_collection.find_one({
                    "hotel_id": hotel_id,
                    "date": check_date,
                    "max_guests": {"$gte": guests}
                })
                if result and result.get("available_rooms", 0) < min_available:
                    min_available = result["available_rooms"]
            
            return AvailabilityResult(
                available=True,
                available_rooms=int(min_available) if min_available != float('inf') else 0
            )
            
        except Exception as e:
            print(f"Availability check error: {e}")
            # On error, assume not available
            return AvailabilityResult(available=False, available_rooms=0)
    
    async def filter_available_hotels(
        self,
        hotel_ids: List[str],
        check_in: date,
        check_out: date,
        guests: int = 1
    ) -> List[str]:
        """
        Filter a list of hotel IDs to only those with availability.
        
        Args:
            hotel_ids: List of hotel IDs to check
            check_in: Check-in date
            check_out: Check-out date
            guests: Number of guests
            
        Returns:
            List of hotel IDs that have availability
        """
        available_hotels = []
        
        for hotel_id in hotel_ids:
            result = await self.check_availability(hotel_id, check_in, check_out, guests)
            if result.available:
                available_hotels.append(hotel_id)
        
        return available_hotels

# Singleton instance
availability_service = AvailabilityService()
