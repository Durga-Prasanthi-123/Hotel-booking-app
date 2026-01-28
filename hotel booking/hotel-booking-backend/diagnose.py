import requests
import json

print("Testing Backend Connectivity...\n")

# Test 1: Root endpoint
print("1. Testing root endpoint (http://localhost:8000/)...")
try:
    response = requests.get("http://localhost:8000/", timeout=5)
    print(f"   ✓ Status: {response.status_code}")
    print(f"   ✓ Response: {response.json()}\n")
except Exception as e:
    print(f"   ✗ Error: {e}\n")

# Test 2: Registration endpoint
print("2. Testing registration endpoint...")
try:
    response = requests.post(
        "http://localhost:8000/api/v1/auth/register",
        json={
            "username": "testuser456",
            "email": "testuser456@example.com",
            "password": "Test@1234"
        },
        timeout=5
    )
    print(f"   Status: {response.status_code}")
    if response.status_code == 200:
        print(f"   ✓ Registration successful!")
        print(f"   Response: {response.json()}\n")
    else:
        print(f"   Response: {response.text}\n")
except requests.exceptions.ConnectionError as e:
    print(f"   ✗ Connection Error: Cannot connect to backend")
    print(f"   Make sure backend is running on http://localhost:8000\n")
except requests.exceptions.Timeout:
    print(f"   ✗ Timeout: Backend is not responding\n")
except Exception as e:
    print(f"   ✗ Error: {e}\n")

# Test 3: CORS headers
print("3. Testing CORS headers...")
try:
    response = requests.options(
        "http://localhost:8000/api/v1/auth/register",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type"
        },
        timeout=5
    )
    print(f"   Status: {response.status_code}")
    cors_headers = {k: v for k, v in response.headers.items() if 'access-control' in k.lower()}
    if cors_headers:
        print(f"   ✓ CORS headers present:")
        for k, v in cors_headers.items():
            print(f"     - {k}: {v}")
    else:
        print(f"   ✗ No CORS headers found")
    print()
except Exception as e:
    print(f"   ✗ Error: {e}\n")

print("=" * 60)
print("Summary:")
print("If all tests pass, the backend is working correctly.")
print("If frontend still shows 'Network Error', check:")
print("  1. Frontend is running on http://localhost:5173")
print("  2. Browser console for detailed error messages")
print("  3. Browser is not blocking requests (check DevTools)")
