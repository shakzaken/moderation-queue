from typing import List, Dict
from src.posts_api.db.database import db
from src.posts_api.models.posts_model import PostCreate, PostModel


class PostRepository:
    def __init__(self):
        self.collection = db["posts"]

    async def fetch_posts(self) -> List[PostModel]:
        # Simulate async DB call
        posts_cursor = self.collection.find()
        posts_docs = await posts_cursor.to_list(length=None)
        posts = [PostModel(**post_doc, id= str(post_doc["_id"])) for post_doc in posts_docs]
        return posts

    async def create_post(self,post:PostCreate) -> PostModel:
        post_dict = post.model_dump()
        result = await self.collection.insert_one(post_dict)
        post_dict["id"] = str(result.inserted_id)
        post_model = PostModel(**post_dict)
        return post_model


