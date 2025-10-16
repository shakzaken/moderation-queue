import logging
from src.posts_api.models.user_model import UserCreate, UserModel
from fastapi import HTTPException

from src.posts_api.repositories.users_repository import UsersRepository
from src.posts_api.services.auth_service import AuthService

logger = logging.getLogger(__name__)


class UsersService:
    def __init__(self, users_repository, auth_service):
        self.users_repository: UsersRepository = users_repository
        self.auth_service: AuthService = auth_service

    async def get_user(self, user_id) -> UserModel | None:
        try:
            return await self.users_repository.get_user_by_id(user_id)
        except Exception as e:
            logger.exception(f"Error getting user {user_id}: {e}")
            raise HTTPException(status_code=500, detail="Internal server error")

    async def create_user(self, user_data: UserCreate) -> UserModel:
        try:
            user_data.password = self.auth_service.hash_password(user_data.password)
            return await self.users_repository.create_user(user_data)
        except Exception as e:
            logger.exception(f"Error creating user: {e}")
            raise HTTPException(status_code=500, detail="Internal server error")

    async def delete_user(self, user_id) -> bool:
        try:
            return await self.users_repository.delete_user(user_id)
        except Exception as e:
            logger.exception(f"Error deleting user {user_id}: {e}")
            raise HTTPException(status_code=500, detail="Internal server error")

    async def login_user(self, email, password) -> str:
        try:
            user_model: UserModel | None = await self.users_repository.get_user_by_email(email)
            if not user_model:
                logger.warning(f"Login failed: User not found for email {email}")
                raise HTTPException(status_code=404, detail="User not found")
            if not self.auth_service.verify_password(password, user_model.password):
                logger.warning(f"Login failed: Invalid credentials for email {email}")
                raise HTTPException(status_code=401, detail="Invalid credentials")
            token = self.auth_service.generate_token(user_model)
            return token
        except HTTPException:
            raise
        except Exception as e:
            logger.exception(f"Error logging in user {email}: {e}")
            raise HTTPException(status_code=500, detail="Internal server error")
