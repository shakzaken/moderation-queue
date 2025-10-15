from src.posts_api.db.database import db
from src.posts_api.models.user_model import UserCreate, UserModel


class UsersRepository:
    def __init__(self):
        self.collection = db['users']


    async def get_user_by_id(self, user_id: str):
        user_doc = await self.collection.find_one({"_id": user_id})
        return user_doc

    async def create_user(self, user_data: UserCreate):
        user_dict = user_data.model_dump()
        result = await self.collection.insert_one(user_dict)
        user_dict["id"] = str(result.inserted_id)
        return user_dict

    async def delete_user(self, user_id: str):
        result = await self.collection.delete_one({"_id": user_id})
        return result.deleted_count == 1

    async def get_user_by_email(self, email: str) -> UserModel | None:
        user_doc = await self.collection.find_one({"email": email})
        user_model = UserModel(**user_doc, id=str(user_doc["_id"])) if user_doc else None
        return user_model
