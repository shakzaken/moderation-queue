from typing import List, Dict

from bson import ObjectId

from src.posts_api.db.database import db
from src.posts_api.models.posts_model import PostCreate, PostModel


class PostRepository:
    def __init__(self):
        self.collection = db["posts"]

    async def fetch_posts(self) -> List[PostModel]:
        posts_cursor = self.collection.find()
        posts_docs = await posts_cursor.to_list(length=None)
        posts = [self.__convert_post_doc_to_model(post_doc) for post_doc in posts_docs]
        return posts

    async def fetch_post_by_id(self, post_id: str) -> PostModel:
        post_doc = await self.collection.find_one({"_id": post_id})
        if post_doc:
            return PostModel(**post_doc, id=str(post_doc["_id"]))
        return None

    async def create_post(self,post:PostCreate, user_id: str) -> PostModel:
        post_dict = post.model_dump()
        post_dict["user_id"] = ObjectId(user_id)
        result = await self.collection.insert_one(post_dict)
        post_dict["id"] = str(result.inserted_id)
        post_dict["user_id"] = str(post_dict["user_id"])
        post_model = PostModel(**post_dict)
        return post_model

    async def update_post(self, post_id: str, post: PostCreate) -> PostModel:
        post_dict = post.model_dump()
        await self.collection.update_one({"_id": post_id}, {"$set": post_dict})
        post_dict["id"] = post_id
        post_dict["user_id"] = str(post_dict.get("user_id", ""))
        updated_post = PostModel(**post_dict)
        return updated_post

    async def delete_post(self, post_id: str) -> bool:
        post_objid = ObjectId(post_id)
        result = await self.collection.delete_one({"_id": post_objid})
        return result.deleted_count == 1

    def __convert_post_doc_to_model(self, post_doc: Dict) -> PostModel:
        post_doc["user_id"] = str(post_doc["user_id"])
        post_doc["id"] = str(post_doc["_id"])
        return PostModel(**post_doc)


