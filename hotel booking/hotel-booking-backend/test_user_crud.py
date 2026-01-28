import requests

BASE_URL = "http://localhost:8000/api/v1"

def test_user_flow():
    # 1. Register a new user
    username = "testuser_crud"
    email = "testuser_crud@example.com"
    password = "Password123!"
    
    print(f"Registering user {username}...")
    try:
        resp = requests.post(f"{BASE_URL}/auth/register", json={
            "username": username,
            "email": email,
            "password": password
        })
        if resp.status_code == 400 and "already registered" in resp.text:
            print("User already exists, proceeding to login...")
        else:
            resp.raise_for_status()
            print("Registration successful")
    except Exception as e:
        print(f"Registration error (might be okay if exists): {e}")

    # 2. Login to get token
    print("Logging in...")
    resp = requests.post(f"{BASE_URL}/auth/login", json={
        "email": email,
        "password": password
    })
    resp.raise_for_status()
    token = resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    print("Login successful, token received")

    # 3. Get User Details
    print("Fetching user details...")
    resp = requests.get(f"{BASE_URL}/users/me", headers=headers)
    resp.raise_for_status()
    user = resp.json()
    print(f"User details: {user['username']} ({user['email']})")
    assert user["username"] == username

    # 4. Update User Details
    new_username = "testuser_updated"
    print(f"Updating username to {new_username}...")
    resp = requests.put(f"{BASE_URL}/users/me", headers=headers, json={
        "username": new_username
    })
    resp.raise_for_status()
    updated_user = resp.json()
    print(f"Updated user: {updated_user['username']}")
    assert updated_user["username"] == new_username

    # 5. Revert change (cleanup)
    print("Reverting username...")
    requests.put(f"{BASE_URL}/users/me", headers=headers, json={
        "username": username
    })
    print("Test complete!")

if __name__ == "__main__":
    try:
        test_user_flow()
    except Exception as e:
        print(f"Test FAILED: {e}")
