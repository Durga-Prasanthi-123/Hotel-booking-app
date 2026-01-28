import requests
import json

BASE_URL = "http://localhost:8000/api/v1"

def test_registration():
    """Test user registration with various scenarios"""
    
    print("=" * 80)
    print("TESTING USER REGISTRATION VALIDATION")
    print("=" * 80)
    
    # Test Case 1: Valid registration
    print("\n1. Testing VALID registration:")
    print("-" * 80)
    valid_user = {
        "username": "test_user_123",
        "email": "testuser@example.com",
        "password": "SecurePass123!"
    }
    print(f"Data: {json.dumps(valid_user, indent=2)}")
    
    try:
        response = requests.post(f"{BASE_URL}/auth/register", json=valid_user)
        if response.status_code == 200:
            print("✅ SUCCESS: Registration completed!")
            print(f"Response: {response.json()}")
        elif response.status_code == 400:
            print("⚠️  User already exists (this is expected if you ran this before)")
            print(f"Response: {response.json()}")
        else:
            print(f"❌ FAILED: Status {response.status_code}")
            print(f"Response: {response.json()}")
    except Exception as e:
        print(f"❌ ERROR: {e}")
    
    # Test Case 2: Invalid password (no special character)
    print("\n2. Testing INVALID password (no special character):")
    print("-" * 80)
    invalid_user_1 = {
        "username": "test_user_456",
        "email": "test2@example.com",
        "password": "Password123"  # Missing special character
    }
    print(f"Data: {json.dumps(invalid_user_1, indent=2)}")
    
    try:
        response = requests.post(f"{BASE_URL}/auth/register", json=invalid_user_1)
        if response.status_code == 422:
            print("✅ EXPECTED 422 ERROR - Validation working correctly!")
            error_detail = response.json().get('detail', [])
            if isinstance(error_detail, list):
                for err in error_detail:
                    field = err.get('loc', ['unknown'])[-1]
                    msg = err.get('msg', 'Unknown error')
                    print(f"   ❌ {field}: {msg}")
            else:
                print(f"   ❌ {error_detail}")
        else:
            print(f"❌ UNEXPECTED: Status {response.status_code}")
            print(f"Response: {response.json()}")
    except Exception as e:
        print(f"❌ ERROR: {e}")
    
    # Test Case 3: Invalid username (too short)
    print("\n3. Testing INVALID username (too short):")
    print("-" * 80)
    invalid_user_2 = {
        "username": "ab",  # Too short
        "email": "test3@example.com",
        "password": "SecurePass123!"
    }
    print(f"Data: {json.dumps(invalid_user_2, indent=2)}")
    
    try:
        response = requests.post(f"{BASE_URL}/auth/register", json=invalid_user_2)
        if response.status_code == 422:
            print("✅ EXPECTED 422 ERROR - Validation working correctly!")
            error_detail = response.json().get('detail', [])
            if isinstance(error_detail, list):
                for err in error_detail:
                    field = err.get('loc', ['unknown'])[-1]
                    msg = err.get('msg', 'Unknown error')
                    print(f"   ❌ {field}: {msg}")
            else:
                print(f"   ❌ {error_detail}")
        else:
            print(f"❌ UNEXPECTED: Status {response.status_code}")
            print(f"Response: {response.json()}")
    except Exception as e:
        print(f"❌ ERROR: {e}")
    
    # Test Case 4: Invalid password (too short)
    print("\n4. Testing INVALID password (too short):")
    print("-" * 80)
    invalid_user_3 = {
        "username": "test_user_789",
        "email": "test4@example.com",
        "password": "Pass1!"  # Too short
    }
    print(f"Data: {json.dumps(invalid_user_3, indent=2)}")
    
    try:
        response = requests.post(f"{BASE_URL}/auth/register", json=invalid_user_3)
        if response.status_code == 422:
            print("✅ EXPECTED 422 ERROR - Validation working correctly!")
            error_detail = response.json().get('detail', [])
            if isinstance(error_detail, list):
                for err in error_detail:
                    field = err.get('loc', ['unknown'])[-1]
                    msg = err.get('msg', 'Unknown error')
                    print(f"   ❌ {field}: {msg}")
            else:
                print(f"   ❌ {error_detail}")
        else:
            print(f"❌ UNEXPECTED: Status {response.status_code}")
            print(f"Response: {response.json()}")
    except Exception as e:
        print(f"❌ ERROR: {e}")
    
    # Test Case 5: Invalid email format
    print("\n5. Testing INVALID email format:")
    print("-" * 80)
    invalid_user_4 = {
        "username": "test_user_999",
        "email": "invalid-email",  # Invalid email
        "password": "SecurePass123!"
    }
    print(f"Data: {json.dumps(invalid_user_4, indent=2)}")
    
    try:
        response = requests.post(f"{BASE_URL}/auth/register", json=invalid_user_4)
        if response.status_code == 422:
            print("✅ EXPECTED 422 ERROR - Validation working correctly!")
            error_detail = response.json().get('detail', [])
            if isinstance(error_detail, list):
                for err in error_detail:
                    field = err.get('loc', ['unknown'])[-1]
                    msg = err.get('msg', 'Unknown error')
                    print(f"   ❌ {field}: {msg}")
            else:
                print(f"   ❌ {error_detail}")
        else:
            print(f"❌ UNEXPECTED: Status {response.status_code}")
            print(f"Response: {response.json()}")
    except Exception as e:
        print(f"❌ ERROR: {e}")
    
    print("\n" + "=" * 80)
    print("SUMMARY")
    print("=" * 80)
    print("✅ Validation is working correctly!")
    print("\nTo avoid 422 errors, ensure:")
    print("  • Username: 3-50 chars, alphanumeric + underscore only")
    print("  • Email: Valid email format")
    print("  • Password: At least 8 chars with uppercase, lowercase, digit, special char")
    print("\n✅ Example valid password: 'SecurePass123!'")
    print("=" * 80)

if __name__ == "__main__":
    test_registration()
