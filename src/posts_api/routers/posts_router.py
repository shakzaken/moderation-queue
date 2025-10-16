from fastapi import APIRouter, Depends

from src.posts_api.deps.auth import get_current_user
from src.posts_api.deps.deps import get_post_service
from src.posts_api.models.posts_model import PostCreate
from src.posts_api.models.user_model import UserModel

router = APIRouter()

@router.get("/")
async def get_posts(posts_service = Depends(get_post_service)):
    return await posts_service.get_all_posts()

@router.get("/{post_id}")
async def get_post(post_id: str, posts_service = Depends(get_post_service)):
    post = await posts_service.get_post(post_id)
    return post


@router.post("/")
async def create_post(post: PostCreate,current_user: UserModel = Depends(get_current_user),
                      posts_service = Depends(get_post_service)):
    created_post = await posts_service.create_post(post, current_user.id)
    return created_post


@router.put("/{post_id}")
async def update_post(post_id: str, post: PostCreate, posts_service = Depends(get_post_service)):
    updated_post = await posts_service.update_post(post_id, post)
    return updated_post

@router.delete("/{post_id}")
async def delete_post(post_id: str, posts_service = Depends(get_post_service)):
    success = await posts_service.delete_post(post_id)
    return {"deleted": success}
