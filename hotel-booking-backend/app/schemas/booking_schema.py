from pydantic import BaseModel, EmailStr, field_validator
from datetime import datetime
from typing import Optional

class BookingBase(BaseModel):
    hotel_id: str
    check_in: datetime
    check_out: datetime
    guests: int = 1
    room_type: str = "Standard"
    num_rooms: int = 1
    
    # Guest Information (Optional in Base for backward compatibility)
    guest_name: Optional[str] = "Guest"
    guest_email: Optional[EmailStr] = None
    guest_phone: Optional[str] = None
    guest_age: Optional[int] = None
    special_requests: Optional[str] = None
    
    @field_validator('guest_phone')
    @classmethod
    def validate_phone(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        # Remove spaces and dashes for validation
        cleaned = v.replace(' ', '').replace('-', '')
        if not cleaned.isdigit() or len(cleaned) != 10:
            raise ValueError('Phone number must be 10 digits')
        return v
    
    @field_validator('guest_age')
    @classmethod
    def validate_age(cls, v: Optional[int]) -> Optional[int]:
        if v is not None and (v < 1 or v > 120):
            raise ValueError('Age must be between 1 and 120')
        return v

class BookingCreate(BookingBase):
    # Make guest fields required for new bookings
    guest_name: str
    guest_email: EmailStr
    guest_phone: str

    guest_name: str
    guest_email: EmailStr
    guest_phone: str

class BookingCancelRequest(BaseModel):
    reason: str

class BookingResponse(BookingBase):
    id: str
    user_id: str
    status: str
    cancellation_reason: Optional[str] = None
    hotel_name: Optional[str] = None  # Enriched field
    
    # Guest info will be inherited from BookingBase (Optional)

    class Config:
        from_attributes = True
