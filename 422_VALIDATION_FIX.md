# 422 Validation Error - Solution Guide

## Understanding 422 Errors

A **422 Unprocessable Entity** error occurs when the server understands the request but cannot process it due to validation failures. In your hotel booking application, this typically happens during:

1. **User Registration**
2. **Creating Bookings**
3. **Updating User Information**

---

## Common Causes and Solutions

### 1. **User Registration Validation**

#### Password Requirements (STRICT)
Your backend requires passwords to meet ALL of these criteria:

✅ **Minimum 8 characters**
✅ **At least one uppercase letter** (A-Z)
✅ **At least one lowercase letter** (a-z)
✅ **At least one digit** (0-9)
✅ **At least one special character** (!@#$%^&*(),.?":{}|<>)

**❌ Invalid Examples:**
- `password` - Missing uppercase, digit, special character
- `Password` - Missing digit, special character
- `Password1` - Missing special character
- `pass!1A` - Too short (less than 8 characters)

**✅ Valid Examples:**
- `Password123!`
- `MyP@ssw0rd`
- `SecurePass1!`
- `T3st@1234`

#### Username Requirements
✅ **3-50 characters**
✅ **Only alphanumeric characters and underscores** (a-z, A-Z, 0-9, _)
✅ **No spaces or special characters** (except underscore)

**❌ Invalid Examples:**
- `ab` - Too short
- `my user` - Contains space
- `user@123` - Contains special character (@)
- `user-name` - Contains hyphen

**✅ Valid Examples:**
- `john_doe`
- `user123`
- `JohnDoe2024`
- `test_user_1`

#### Email Requirements
✅ **Valid email format** (e.g., user@example.com)

---

### 2. **Booking Creation Validation**

#### Required Fields:
```json
{
  "hotel_id": "string (valid MongoDB ObjectId)",
  "check_in": "datetime (ISO 8601 format)",
  "check_out": "datetime (ISO 8601 format)",
  "guests": 1, // integer, default 1
  "room_type": "Standard", // string, default "Standard"
  "num_rooms": 1 // integer, default 1
}
```

**Common Issues:**

❌ **Invalid date format:**
```json
{
  "check_in": "2024-12-25"  // Missing time
}
```

✅ **Correct date format:**
```json
{
  "check_in": "2024-12-25T14:00:00",
  "check_out": "2024-12-26T12:00:00"
}
```

---

## Frontend Implementation

### Error Handling in Registration

The frontend already handles validation errors properly:

```javascript
try {
    await register(username, email, password);
} catch (error) {
    // Handles 422 validation errors
    if (error.response?.data?.detail) {
        if (Array.isArray(error.response.data.detail)) {
            // Pydantic validation errors
            message = error.response.data.detail.map(err => {
                const field = err.loc ? err.loc[err.loc.length - 1] : 'Field';
                return `${field}: ${err.msg}`;
            }).join('\n');
        } else {
            message = error.response.data.detail;
        }
    }
    setError(message);
}
```

---

## Testing the Fix

### 1. **Test Valid Registration**

**Valid User Data:**
```json
{
  "username": "john_doe",
  "email": "john@example.com",
  "password": "SecurePass123!"
}
```

**cURL Command:**
```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "email": "john@example.com",
    "password": "SecurePass123!"
  }'
```

### 2. **Test Invalid Registration (to see 422 error)**

**Invalid Password (no special character):**
```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "email": "john@example.com",
    "password": "Password123"
  }'
```

**Expected 422 Response:**
```json
{
  "detail": [
    {
      "loc": ["body", "password"],
      "msg": "Password must contain at least one special character",
      "type": "value_error"
    }
  ]
}
```

---

## Quick Fix Checklist

When you encounter a 422 error:

- [ ] Check password meets ALL requirements (8 chars, uppercase, lowercase, digit, special char)
- [ ] Check username is 3-50 characters and only alphanumeric + underscore
- [ ] Check email is valid format
- [ ] Check all required fields are provided
- [ ] Check date/time fields are in ISO 8601 format
- [ ] Check the frontend error message for specific validation failures

---

## Backend Validation Location

If you need to modify validation rules:

- **User validation:** `app/schemas/user_schema.py`
- **Booking validation:** `app/schemas/booking_schema.py`
- **Auth validation:** `app/schemas/auth_schema.py`

---

## Summary

✅ **The frontend already displays validation requirements**
✅ **The frontend already handles 422 errors properly**
✅ **Users just need to follow the password requirements**

**Most common fix:** Use a password like `Password123!` instead of simpler passwords.
