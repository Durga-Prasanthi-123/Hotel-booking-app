from app.db.client import db
from app.models.user import User
from app.schemas.user_schema import UserCreate
from bson import ObjectId

async def get_user_by_id(user_id: str):
    user_doc = await db.users.find_one({"_id": ObjectId(user_id)})
    if user_doc:
        return user_doc
    return None

async def update_user(user_id: str, update_data: dict):
    # Filter out None values
    update_data = {k: v for k, v in update_data.items() if v is not None}
    
    if not update_data:
        return None

    result = await db.users.update_one(
        {"_id": ObjectId(user_id)},
        {"$set": update_data}
    )
    
    if result.modified_count > 0:
        return await get_user_by_id(user_id)
    return None
