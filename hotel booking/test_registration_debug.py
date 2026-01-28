import requests
import json

url = "http://localhost:8000/api/v1/auth/register"
data = {
    "username": "debuguser2",
    "email": "debuguser2@example.com",
    "password": "TestPass123!"
}

try:
    response = requests.post(url, json=data)
    print(f"Status Code: {response.status_code}")
    print(f"\nFull Response Text:")
    print(response.text)
    
    if response.status_code == 200:
        print("\nSUCCESS!")
    else:
        print("\nFAILED!")
except Exception as e:
    print(f"Error: {type(e).__name__}: {e}")
