import logging
import asyncio

logger = logging.getLogger(__name__)

class NotificationService:
    def __init__(self):
        # Placeholder for real credentials
        self.smtp_server = "smtp.gmail.com"
        self.smtp_port = 587
        self.sender_email = "your-email@example.com"

    async def send_booking_email(self, to_email: str, booking_details: dict):
        """
        Simulates sending a booking confirmation email.
        """
        subject = f"Booking Confirmation - {booking_details.get('hotel_name', 'Hotel Service')}"
        
        # Format dates nicely if they are strings, otherwise safe string conversion
        check_in = str(booking_details.get('check_in', '')).split('T')[0]
        check_out = str(booking_details.get('check_out', '')).split('T')[0]
        
        body = f"""
        -------------------------------------------------------------
        FROM: {self.sender_email}
        TO: {to_email}
        SUBJECT: {subject}
        -------------------------------------------------------------
        Dear {booking_details.get('guest_name', 'Guest')},

        🎉 Your booking is confirmed!

        🏨 Hotel: {booking_details.get('hotel_name', 'Selected Hotel')}
        📍 Location: {booking_details.get('location', 'N/A')}
        
        📅 Check-in:  {check_in}
        📅 Check-out: {check_out}
        
        🛏 Rooms: {booking_details.get('num_rooms', 1)} ({booking_details.get('room_type', 'Standard')})
        👥 Guests: {booking_details.get('guests', 1)}
        
        💰 Amount Paid: ₹{booking_details.get('amount_paid', 0)}
        💳 Payment: {booking_details.get('payment_method', 'N/A')}
        🆔 Transaction ID: {booking_details.get('transaction_id', 'N/A')}
        
        Special Requests: {booking_details.get('special_requests', 'None')}
        
        Thank you for booking with us!
        -------------------------------------------------------------
        """
        
        # Simulate network delay for sending email
        # logger.info("Connecting to SMTP server...")
        # await asyncio.sleep(0.5) 
        
        logger.info(body)
        print(body) # Print to console so it's visible in terminal logs
        return True

    async def send_booking_sms(self, phone_number: str, booking_details: dict):
        """
        Simulates sending a booking confirmation SMS.
        """
        hotel_name = booking_details.get('hotel_name', 'Hotel')
        check_in = str(booking_details.get('check_in', '')).split('T')[0]
        
        message = f"""
        [SMS] To {phone_number}:
        Booking Confirmed! {hotel_name} on {check_in}. 
        Booking ID: {booking_details.get('id')}. 
        Happy Stay! 🏨
        """
        
        # logger.info("Sending SMS...")
        # await asyncio.sleep(0.2)
        
        logger.info(message)
        print(message)
        return True

notification_service = NotificationService()
