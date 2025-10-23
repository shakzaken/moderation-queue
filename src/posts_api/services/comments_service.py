import logging
from fastapi import HTTPException

from src.common.comment_model import CommentCreate
from src.posts_api.queue.comments_producer import CommentsProducer
from src.posts_api.repositories.comments_repository import CommentsRepository

logger = logging.getLogger(__name__)

class CommentsService:
    def __init__(self, comments_repository: CommentsRepository,comments_producer: CommentsProducer):
        self.comments_repository : CommentsRepository = comments_repository
        self.comments_producer: CommentsProducer = comments_producer

    async def add_comment(self, post_id, user_id, comment_create: CommentCreate):
        try:
            comment = await self.comments_repository.add_comment(post_id, user_id, comment_create)
            await self.comments_producer.comment_created(comment)
            return comment
        except Exception as e:
            logger.exception(f"Error adding comment: {e}")
            raise HTTPException(status_code=500, detail="Failed to add comment")

    async def get_comments(self, post_id):
        try:
            return await self.comments_repository.get_comments_by_post_id(post_id)
        except Exception as e:
            logger.exception(f"Error getting comments for post {post_id}: {e}")
            raise HTTPException(status_code=500, detail="Failed to get comments")

    async def get_comment(self, comment_id):
        try:
            comment = await self.comments_repository.get_comment_by_id(comment_id)
            if not comment:
                raise HTTPException(status_code=404, detail="Comment not found")
            return comment
        except HTTPException:
            raise
        except Exception as e:
            logger.exception(f"Error getting comment {comment_id}: {e}")
            raise HTTPException(status_code=500, detail="Failed to get comment")

    async def delete_comment(self, comment_id, user_id):
        try:
            comment = await self.comments_repository.get_comment_by_id(comment_id)
            if comment and comment.user_id == user_id:
                return await self.comments_repository.delete_comment(comment_id)
            logger.warning(f"Unauthorized delete attempt for comment {comment_id} by user {user_id}")
            raise HTTPException(status_code=403, detail="Not authorized to delete this comment")
        except HTTPException:
            raise
        except Exception as e:
            logger.exception(f"Error deleting comment {comment_id}: {e}")
            raise HTTPException(status_code=500, detail="Failed to delete comment")
