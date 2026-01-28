import requests

# Test if backend is reachable
try:
    response = requests.get("http://localhost:8000/")
    print(f"Backend root endpoint: {response.status_code}")
    print(f"Response: {response.json()}")
except Exception as e:
    print(f"Error connecting to backend: {e}")

# Test registration
try:
    response = requests.post(
        "http://localhost:8000/api/v1/auth/register",
        json={
            "username": "testuser123",
            "email": "testuser123@example.com",
            "password": "Test@1234"
        }
    )
    print(f"\nRegistration test: {response.status_code}")
    print(f"Response: {response.text}")
except Exception as e:
    print(f"Error during registration: {e}")
