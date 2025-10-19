from typing import List
import logging

from fastapi import HTTPException, status

from src.posts_api.repositories.posts_repository import PostRepository
from src.posts_api.models.posts_model import PostCreate, PostModel

logger = logging.getLogger(__name__)


class PostService:
    def __init__(self, repository: PostRepository):
        self.repository = repository

    async def get_all_posts(self) -> List[PostModel]:
        try:
            return await self.repository.fetch_posts()
        except Exception:
            logger.exception("Failed to fetch all posts")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Could not fetch posts",
            )

    async def get_post(self, post_id: str) -> PostModel:
        try:
            post = await self.repository.fetch_post_by_id(post_id)
            if not post:
                logger.warning("Post not found: post_id=%s", post_id)
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Post not found",
                )
            return post
        except HTTPException:
            raise
        except Exception:
            logger.exception("Failed to fetch post: post_id=%s", post_id)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Could not fetch post",
            )

    async def create_post(self, post: PostCreate, user_id: str) -> PostModel:
        try:
            return await self.repository.create_post(post, user_id)
        except ValueError as ve:
            logger.warning("Invalid input when creating post: user_id=%s error=%s", user_id, ve)
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(ve),
            )
        except Exception:
            logger.exception("Failed to create post: user_id=%s", user_id)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Could not create post",
            )

    async def update_post(self, post_id: str, post: PostCreate) -> PostModel:
        try:
            updated = await self.repository.update_post(post_id, post)
            if not updated:
                logger.warning("Post update failed / not found: post_id=%s", post_id)
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Post not found",
                )
            return updated
        except HTTPException:
            raise
        except ValueError as ve:
            logger.warning("Invalid input when updating post: post_id=%s error=%s", post_id, ve)
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(ve),
            )
        except Exception:
            logger.exception("Failed to update post: post_id=%s", post_id)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Could not update post",
            )

    async def delete_post(self, post_id: str) -> bool:
        try:
            deleted = await self.repository.delete_post(post_id)
            if not deleted:
                logger.warning("Post delete failed / not found: post_id=%s", post_id)
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Post not found",
                )
            return True
        except HTTPException:
            raise
        except Exception:
            logger.exception("Failed to delete post: post_id=%s", post_id)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Could not delete post",
            )
