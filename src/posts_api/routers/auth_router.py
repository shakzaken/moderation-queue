from fastapi import APIRouter, Depends

from src.posts_api.deps.deps import get_users_service, get_current_user
from src.posts_api.models.user_model import UserCreate, UserLogin

router = APIRouter()

@router.post("/login")
async def login(user_login: UserLogin, users_service = Depends(get_users_service)):
    token = users_service.login_user(user_login.email, user_login.password)
    return {"access_token": token, "token_type": "bearer"}


@router.post("/register")
async def register(user_create: UserCreate, users_service = Depends(get_users_service)):
    created_user = users_service.create_user(user_create)
    return created_user


@router.post("/me")
async def get_me(current_user = Depends(get_current_user)):
    return current_user
