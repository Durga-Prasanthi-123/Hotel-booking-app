from fastapi import APIRouter, Depends, HTTPException
from app.schemas.user_schema import UserCreate, UserResponse
from app.schemas.auth_schema import LoginRequest, TokenResponse
from app.services.auth_service import register_user, authenticate_user
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

@router.post("/register", response_model=UserResponse)
async def register(user_data: UserCreate):
    try:
        logger.info(f"Registration attempt for user: {user_data.username}")
        result = await register_user(user_data)
        logger.info(f"Registration successful for user: {user_data.username}")
        return result
    except Exception as e:
        logger.error(f"Registration failed: {type(e).__name__}: {str(e)}")
        raise

@router.post("/login", response_model=TokenResponse)
async def login(login_data: LoginRequest):
    return await authenticate_user(login_data)
