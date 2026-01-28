import requests
import sys

url = "http://localhost:8000/api/v1/auth/register"
data = {
    "username": "durga",
    "email": "durga@gmail.com",
    "password": "Durga@123"
}

print(f"Attempting to register user: {data['username']}")
print(f"URL: {url}")
print(f"Data: {data}\n")

try:
    response = requests.post(url, json=data, timeout=10)
    print(f"Status Code: {response.status_code}")
    print(f"Headers: {dict(response.headers)}")
    print(f"\nResponse Body:")
    print(response.text)
    
    if response.status_code == 200:
        print("\n✓ SUCCESS! User registered successfully!")
    else:
        print(f"\n✗ FAILED with status {response.status_code}")
        
except requests.exceptions.ConnectionError as e:
    print(f"✗ CONNECTION ERROR: {e}")
    print("\nBackend is not accessible. Please check:")
    print("  1. Backend is running: python -m uvicorn app.main:app --reload")
    print("  2. Backend is on port 8000")
    sys.exit(1)
except requests.exceptions.Timeout:
    print("✗ TIMEOUT: Backend took too long to respond")
    sys.exit(1)
except Exception as e:
    print(f"✗ ERROR: {e}")
    sys.exit(1)
