import requests

BASE_URL = "http://localhost:8000/api/v1"

def test_get_bookings():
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

    # 2. Get Bookings with trailing slash
    headers = {"Authorization": f"Bearer {token}", "Origin": "http://localhost:5173"}
    print("Fetching bookings with slash and Origin header...")
    resp = requests.get(f"{BASE_URL}/bookings/", headers=headers)
    print(f"Status Code: {resp.status_code}")
    if resp.status_code == 200:
        print(f"Bookings found: {len(resp.json())}")
    else:
        print(f"Error: {resp.text}")

    # 3. Get Bookings without trailing slash (for comparison)
    print("Fetching bookings without slash...")
    resp = requests.get(f"{BASE_URL}/bookings", headers=headers)
    print(f"Status Code: {resp.status_code}")

if __name__ == "__main__":
    test_get_bookings()
