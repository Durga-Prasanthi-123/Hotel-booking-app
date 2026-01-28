import requests
from datetime import datetime, timedelta

BASE_URL = "http://localhost:8000/api/v1"

def test_token_lifecycle():
    # 1. Login and get token
    email = "duplicate@example.com"
    password = "Password123!"
    print("Logging in...")
    resp = requests.post(f"{BASE_URL}/auth/login", json={
        "email": email,
        "password": password
    })
    resp.raise_for_status()
    token = resp.json()["access_token"]
    print(f"Token received: {token[:20]}...")
    
    # 2. Immediately test the token
    headers = {"Authorization": f"Bearer {token}"}
    print("\nTesting token immediately...")
    resp = requests.get(f"{BASE_URL}/bookings/", headers=headers)
    print(f"Status Code: {resp.status_code}")
    if resp.status_code == 200:
        print(f"Success! Bookings: {len(resp.json())}")
    else:
        print(f"Error: {resp.text}")
    
    # 3. Test without token
    print("\nTesting without token...")
    resp = requests.get(f"{BASE_URL}/bookings/")
    print(f"Status Code: {resp.status_code}")
    print(f"Response: {resp.text}")

if __name__ == "__main__":
    test_token_lifecycle()
