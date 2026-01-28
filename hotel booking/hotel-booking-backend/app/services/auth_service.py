from app.db.client import db
from app.core.security import get_password_hash, verify_password, create_access_token
from app.models.user import User
from app.schemas.user_schema import UserCreate
from app.schemas.auth_schema import LoginRequest
from app.core.exceptions import AuthException
from fastapi import HTTPException, status
import logging

logger = logging.getLogger(__name__)

async def register_user(user_data: UserCreate):
    try:
        logger.info(f"Checking if user {user_data.email} already exists...")
        existing_user = await db.users.find_one({"email": user_data.email})
        if existing_user:
            logger.warning(f"Email {user_data.email} already registered")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
        
        # Validate password is not empty
        if not user_data.password or len(user_data.password.strip()) == 0:
            logger.error("Password is empty or whitespace only")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Password cannot be empty"
            )
        
        logger.info(f"Hashing password for {user_data.username}...")
        hashed_pw = get_password_hash(user_data.password)
        
        logger.info(f"Creating user object...")
        new_user = User(
            username=user_data.username,
            email=user_data.email,
            hashed_password=hashed_pw
        )
        
        logger.info(f"Inserting user into database...")
        result = await db.users.insert_one(new_user.model_dump(by_alias=True, exclude={"id"}))
        logger.info(f"User inserted with ID: {result.inserted_id}")
        
        # Return response matching UserResponse schema
        response = {
            "id": str(result.inserted_id),
            "username": new_user.username,
            "email": new_user.email,
            "is_active": new_user.is_active
        }
        logger.info(f"Registration successful for {user_data.username}")
        return response
    except HTTPException:
        raise
    except AuthException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error during registration: {type(e).__name__}: {str(e)}", exc_info=True)
        raise

async def authenticate_user(login_data: LoginRequest):
    user = await db.users.find_one({"email": login_data.email})
    if not user or not verify_password(login_data.password, user["hashed_password"]):
        raise AuthException(detail="Invalid credentials")
    
    token = create_access_token(subject=str(user["_id"]))
    return {"access_token": token, "token_type": "bearer"}
