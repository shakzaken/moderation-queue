from fastapi import APIRouter, Depends
from src.posts_api.deps.deps import get_post_service
from src.posts_api.models.posts_model import PostCreate
router = APIRouter()

@router.get("/")
async def get_posts(posts_service = Depends(get_post_service)):
    return await posts_service.get_all_posts()

@router.post("/")
async def create_post(post: PostCreate, posts_service = Depends(get_post_service)):
    created_post = await posts_service.create_post(post)
    return created_post

