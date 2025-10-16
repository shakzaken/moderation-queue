from src.posts_api.repositories.posts_repository import PostRepository
from src.posts_api.models.posts_model import PostCreate, PostModel
from typing import List, Dict

class PostService:
    def __init__(self, repository: PostRepository):
        self.repository = repository

    async def get_all_posts(self) -> List[PostModel]:
        return await self.repository.fetch_posts()

    async def get_post(self, post_id: str) -> PostModel:
        return await self.repository.fetch_post_by_id(post_id)

    async def create_post(self, post: PostCreate, user_id: str) -> PostModel:
        return await self.repository.create_post(post, user_id)

    async def update_post(self, post_id: str, post: PostCreate) -> PostModel:
        return await self.repository.update_post(post_id, post)

    async def delete_post(self, post_id: str) -> bool:
        return await self.repository.delete_post(post_id)


