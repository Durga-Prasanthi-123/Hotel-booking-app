import requests
from datetime import datetime, timedelta

BASE_URL = "http://localhost:8000/api/v1"

def test_booking():
    # 1. Login
    email = "duplicate@example.com"
    password = "Password123!"
    print("Logging in...")
    try:
        resp = requests.post(f"{BASE_URL}/auth/login", json={
            "email": email,
            "password": password
        })
        resp.raise_for_status()
        token = resp.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        print("Login successful")
    except Exception as e:
        print(f"Login failed: {e}")
        return

    # 2. Get a hotel
    print("Fetching hotels...")
    resp = requests.get(f"{BASE_URL}/hotels", params={"location": "Hyderabad"})
    resp.raise_for_status()
    hotels = resp.json()
    if not hotels:
        print("No hotels found in Hyderabad")
        return
    
    hotel_id = hotels[0]["id"]
    print(f"Booking hotel: {hotels[0]['name']} (ID: {hotel_id})")

    # 3. Book the hotel
    check_in = datetime.now() + timedelta(days=1)
    check_out = datetime.now() + timedelta(days=3)
    
    booking_payload = {
        "hotel_id": hotel_id,
        "check_in": check_in.isoformat(),
        "check_out": check_out.isoformat(),
        "guests": 2,
        "room_type": "Deluxe",
        "num_rooms": 1
    }
    
    print(f"Sending booking payload: {booking_payload}")
    
    resp = requests.post(f"{BASE_URL}/bookings", headers=headers, json=booking_payload)
    print(f"Status Code: {resp.status_code}")
    print(f"Response: {resp.text}")

if __name__ == "__main__":
    test_booking()
