from fastapi import APIRouter, Depends, HTTPException, status
from app.schemas.user_schema import UserResponse, UserUpdate
from app.models.user import User
from app.api.deps import get_current_user
from app.services.user_service import update_user
from app.core.security import get_password_hash

router = APIRouter()

@router.get("/me", response_model=UserResponse)
async def read_users_me(current_user: User = Depends(get_current_user)):
    """
    Get current user details
    """
    return {**current_user, "id": str(current_user["_id"])}

@router.put("/me", response_model=UserResponse)
async def update_user_me(
    user_update: UserUpdate,
    current_user: User = Depends(get_current_user)
):
    """
    Update current user details
    """
    update_data = user_update.model_dump(exclude_unset=True)
    
    if "password" in update_data:
        update_data["hashed_password"] = get_password_hash(update_data.pop("password"))
    
    updated_user = await update_user(str(current_user["_id"]), update_data)
    if not updated_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Could not update user"
        )
    return {**updated_user, "id": str(updated_user["_id"])}
