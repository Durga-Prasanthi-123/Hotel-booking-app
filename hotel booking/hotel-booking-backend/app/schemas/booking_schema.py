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
    
    # Guest Information
    guest_name: str
    guest_email: EmailStr
    guest_phone: str
    guest_age: Optional[int] = None
    special_requests: Optional[str] = None
    
    @field_validator('guest_phone')
    @classmethod
    def validate_phone(cls, v: str) -> str:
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
    pass

class BookingResponse(BookingBase):
    id: str
    user_id: str
    status: str
    hotel_name: Optional[str] = None  # Enriched field
    
    # Guest info will be inherited from BookingBase

    class Config:
        from_attributes = True
