from src.posts_api.repositories.posts_repository import PostRepository
from src.posts_api.models.posts_model import PostCreate, PostModel
from typing import List, Dict

class PostService:
    def __init__(self, repository: PostRepository):
        self.repository = repository

    async def get_all_posts(self) -> List[PostModel]:
        return await self.repository.fetch_posts()

    async def create_post(self, post: PostCreate) -> PostModel:
        return await self.repository.create_post(post)

