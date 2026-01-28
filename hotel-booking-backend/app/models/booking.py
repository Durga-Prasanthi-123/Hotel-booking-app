from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime, timezone

class Booking(BaseModel):
    id: Optional[str] = Field(None, alias="_id")
    user_id: str
    hotel_id: str
    check_in: datetime
    check_out: datetime
    guests: int = 1
    room_type: str = "Standard"
    num_rooms: int = 1
    num_rooms: int = 1
    status: str = "confirmed"
    cancellation_reason: Optional[str] = None
    
    # Guest Information
    guest_name: str
    guest_email: str
    guest_phone: str
    guest_age: Optional[int] = None
    special_requests: Optional[str] = None
    
    # Payment Information
    payment_method: Optional[str] = None  # 'card', 'upi', etc.
    payment_status: Optional[str] = "pending"  # 'pending', 'paid', 'failed'
    amount_paid: Optional[float] = None
    transaction_id: Optional[str] = None
    
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    class Config:
        populate_by_name = True
