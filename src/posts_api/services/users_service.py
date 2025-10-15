from src.posts_api.models.user_model import UserCreate, UserModel
from fastapi import HTTPException


class UsersService:
    def __init__(self, users_repository, auth_service):
        self.users_repository = users_repository
        self.auth_service = auth_service

    def get_user(self, user_id):
        return self.users_repository.get_user_by_id(user_id)

    def create_user(self, user_data):
        return self.users_repository.create_user(user_data)

    def delete_user(self, user_id):
        return self.users_repository.delete_user(user_id)

    def login_user(self, email, password):
        user_model: UserModel = self.users_repository.get_user_by_email(email)
        if not user_model:
            raise HTTPException(status_code=404, detail="User not found")
        if not self.auth_service.verify_password(password, user_model.hashed_password):
            raise HTTPException(status_code=401, detail="Invalid credentials")
        token = self.auth_service.create_access_token({"user_id": user_model.id})
        return token
