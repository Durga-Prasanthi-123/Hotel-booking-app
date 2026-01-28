import requests

BASE_URL = "http://localhost:8000/api/v1"

def test_duplicate_registration():
    username = "test_duplicate"
    email = "duplicate@example.com"
    password = "Password123!"

    # First registration
    try:
        requests.post(f"{BASE_URL}/auth/register", json={
            "username": username,
            "email": email,
            "password": password
        })
    except:
        pass

    # Second registration (should fail)
    print("Attempting duplicate registration...")
    resp = requests.post(f"{BASE_URL}/auth/register", json={
        "username": username,
        "email": email,
        "password": password
    })
    print(f"Status Code: {resp.status_code}")
    print(f"Response: {resp.text}")

if __name__ == "__main__":
    test_duplicate_registration()
