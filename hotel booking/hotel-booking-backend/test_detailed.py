import requests
import traceback

url = "http://localhost:8000/api/v1/auth/register"
data = {
    "username": "durga2",
    "email": "durga2@gmail.com",
    "password": "Durga@123"
}

print(f"Testing registration...")
print(f"URL: {url}")
print(f"Data: {data}\n")

try:
    response = requests.post(url, json=data, timeout=10)
    print(f"Status Code: {response.status_code}\n")
    
    print("Response Headers:")
    for k, v in response.headers.items():
        print(f"  {k}: {v}")
    
    print(f"\nResponse Body:")
    print(response.text)
    print()
    
    if response.status_code == 200:
        print("✓ SUCCESS!")
    elif response.status_code == 500:
        print("✗ INTERNAL SERVER ERROR")
        print("This means the backend code has a bug.")
        try:
            error_detail = response.json()
            print(f"Error detail: {error_detail}")
        except:
            pass
    else:
        print(f"✗ FAILED with status {response.status_code}")
        
except Exception as e:
    print(f"✗ EXCEPTION: {e}")
    traceback.print_exc()
