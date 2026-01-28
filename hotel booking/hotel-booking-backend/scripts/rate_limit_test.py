import requests
import time

URL = "http://localhost:8000/api/v1/auth/login"

def test_rate_limit():
    for i in range(20):
        response = requests.post(URL, json={"email": "test@example.com", "password": "password"})
        print(f"Request {i+1}: {response.status_code}")
        time.sleep(0.1)

if __name__ == "__main__":
    test_rate_limit()
