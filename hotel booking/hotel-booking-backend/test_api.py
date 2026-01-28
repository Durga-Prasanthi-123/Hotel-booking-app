import requests
import json

BASE_URL = "http://localhost:8000/api/v1"

def test_registration():
    """Test user registration"""
    print("\n=== Testing Registration ===")
    response = requests.post(f"{BASE_URL}/auth/register", json={
        "username": "testuser",
        "email": "test@example.com",
        "password": "Test@1234"
    })
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    return response.status_code == 200

def test_login():
    """Test user login"""
    print("\n=== Testing Login ===")
    response = requests.post(f"{BASE_URL}/auth/login", json={
        "email": "test@example.com",
        "password": "Test@1234"
    })
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Response: {data}")
    return data.get("access_token") if response.status_code == 200 else None

def create_sample_hotels(token):
    """Create sample hotels"""
    print("\n=== Creating Sample Hotels ===")
    hotels = [
        {
            "name": "Grand Plaza Hotel",
            "description": "Luxury hotel in the heart of the city",
            "location": "New York, USA",
            "price_per_night": 250.00,
            "amenities": ["WiFi", "Pool", "Gym", "Restaurant", "Spa"]
        },
        {
            "name": "Beach Resort Paradise",
            "description": "Beautiful beachfront resort with stunning ocean views",
            "location": "Miami, USA",
            "price_per_night": 350.00,
            "amenities": ["WiFi", "Beach Access", "Pool", "Restaurant", "Bar"]
        },
        {
            "name": "Mountain View Lodge",
            "description": "Cozy lodge with breathtaking mountain views",
            "location": "Colorado, USA",
            "price_per_night": 180.00,
            "amenities": ["WiFi", "Fireplace", "Hiking Trails", "Restaurant"]
        }
    ]
    
    for hotel in hotels:
        response = requests.post(
            f"{BASE_URL}/hotels/",
            json=hotel,
            headers={"Authorization": f"Bearer {token}"} if token else {}
        )
        print(f"Created {hotel['name']}: Status {response.status_code}")

def test_get_hotels():
    """Test getting hotels list"""
    print("\n=== Testing Get Hotels ===")
    response = requests.get(f"{BASE_URL}/hotels/")
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        hotels = response.json()
        print(f"Found {len(hotels)} hotels")
        for hotel in hotels:
            print(f"  - {hotel['name']} (${hotel['price_per_night']}/night)")
    return response.status_code == 200

def test_create_booking(token):
    """Test creating a booking"""
    print("\n=== Testing Create Booking ===")
    # First get a hotel
    response = requests.get(f"{BASE_URL}/hotels/")
    if response.status_code == 200 and len(response.json()) > 0:
        hotel_id = response.json()[0]['id']
        
        booking_response = requests.post(
            f"{BASE_URL}/bookings/",
            json={
                "hotel_id": hotel_id,
                "check_in": "2024-12-25T00:00:00Z",
                "check_out": "2024-12-30T00:00:00Z"
            },
            headers={"Authorization": f"Bearer {token}"}
        )
        print(f"Status: {booking_response.status_code}")
        print(f"Response: {booking_response.json()}")
        return booking_response.status_code == 200
    return False

def main():
    print("Starting Hotel Booking API Tests...")
    
    # Test registration
    test_registration()
    
    # Test login
    token = test_login()
    
    # Create sample hotels
    create_sample_hotels(token)
    
    # Test getting hotels
    test_get_hotels()
    
    # Test booking
    if token:
        test_create_booking(token)
    
    print("\n=== Tests Complete ===")

if __name__ == "__main__":
    main()
