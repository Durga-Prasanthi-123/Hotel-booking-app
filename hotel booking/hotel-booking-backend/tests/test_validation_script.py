import asyncio
from pydantic import ValidationError
from app.schemas.user_schema import UserCreate

def test_validation():
    print("Testing User Validation...")

    # Test Case 1: Valid User
    try:
        UserCreate(
            username="valid_user",
            email="valid@example.com",
            password="StrongPassword1!"
        )
        print("[PASS] Valid user accepted.")
    except ValidationError as e:
        print(f"[FAIL] Valid user rejected: {e}")

    # Test Case 2: Invalid Username (too short)
    try:
        UserCreate(
            username="ab",
            email="valid@example.com",
            password="StrongPassword1!"
        )
        print("[FAIL] Invalid username (too short) accepted.")
    except ValidationError as e:
        print(f"[PASS] Invalid username rejected: {e}")

    # Test Case 3: Invalid Username (special chars)
    try:
        UserCreate(
            username="invalid user!",
            email="valid@example.com",
            password="StrongPassword1!"
        )
        print("[FAIL] Invalid username (special chars) accepted.")
    except ValidationError as e:
        print(f"[PASS] Invalid username rejected: {e}")

    # Test Case 4: Invalid Email
    try:
        UserCreate(
            username="valid_user",
            email="invalid-email",
            password="StrongPassword1!"
        )
        print("[FAIL] Invalid email accepted.")
    except ValidationError as e:
        print(f"[PASS] Invalid email rejected: {e}")

    # Test Case 5: Weak Password (too short)
    try:
        UserCreate(
            username="valid_user",
            email="valid@example.com",
            password="weak"
        )
        print("[FAIL] Weak password (too short) accepted.")
    except ValidationError as e:
        print(f"[PASS] Weak password rejected: {e}")

    # Test Case 6: Weak Password (no number)
    try:
        UserCreate(
            username="valid_user",
            email="valid@example.com",
            password="Password!"
        )
        print("[FAIL] Weak password (no number) accepted.")
    except ValidationError as e:
        print(f"[PASS] Weak password rejected: {e}")

if __name__ == "__main__":
    test_validation()
