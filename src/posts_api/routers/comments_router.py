from fastapi import APIRouter
from fastapi.params import Depends

from src.posts_api.deps.auth import get_current_user
from src.posts_api.deps.deps import get_comments_service
from src.posts_api.models.comment_model import CommentCreate
from src.posts_api.models.user_model import UserModel
from src.posts_api.services.comments_service import CommentsService

router = APIRouter()

@router.post("/posts/{post_id}/comments")
async def add_comment(post_id: str, comment_create: CommentCreate,
                      current_user: UserModel = Depends(get_current_user),
                      comments_service: CommentsService = Depends(get_comments_service)):
    comment = await comments_service.add_comment(post_id,current_user.id, comment_create)
    return comment

@router.get("/posts/{post_id}/comments")
async def get_comments(post_id: str, comments_service: CommentsService = Depends(get_comments_service)):
    comments = await comments_service.get_comments(post_id)
    return comments

@router.get("/comments/{comment_id}")
async def get_comment(comment_id: str, comments_service: CommentsService = Depends(get_comments_service)):
    comment = await comments_service.get_comment(comment_id)
    return comment

@router.delete("/comments/{comment_id}")
async def delete_comment(comment_id: str,
                         comments_service: CommentsService = Depends(get_comments_service),
                         current_user: UserModel = Depends(get_current_user)):
    success = await comments_service.delete_comment(comment_id, current_user.id)
    return {"deleted": success}

