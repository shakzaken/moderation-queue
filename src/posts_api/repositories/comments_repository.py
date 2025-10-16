from bson import ObjectId

from src.posts_api.db.database import db
from src.posts_api.models.comment_model import CommentCreate, CommentModel, CommentStatus


class CommentsRepository:
    def __init__(self):
        self.collection = db["comments"]

    async def get_comment_by_id(self, comment_id: str) -> CommentModel | None:
        comment_objid = ObjectId(comment_id)
        comment_doc = await self.collection.find_one({"_id": comment_objid})
        if comment_doc:
            return self.convert_comment_doc_to_model(comment_doc)
        return None

    async def get_comments_by_post_id(self, post_id: str) -> list[CommentModel]:
        comments_cursor = self.collection.find({"post_id": post_id})
        comments_docs = await comments_cursor.to_list(length=None)
        comments = [self.convert_comment_doc_to_model(comment_doc) for comment_doc in comments_docs]
        return comments

    async def add_comment(self,post_id:str, user_id:str, comment: CommentCreate) -> CommentModel:
        comment_dict = comment.model_dump()
        comment_dict["post_id"] = post_id
        comment_dict["user_id"] = user_id
        result = await self.collection.insert_one(comment_dict)
        comment_dict["id"] = str(result.inserted_id)
        comment_model = CommentModel(**comment_dict)
        return comment_model

    async def delete_comment(self, comment_id: str) -> bool:
        comment_objid = ObjectId(comment_id)
        result = await self.collection.delete_one({"_id": comment_objid})
        return result.deleted_count == 1

    def convert_comment_doc_to_model(self, comment_doc: dict) -> CommentModel:
        if "id" in comment_doc:
           comment_doc["id"] = str(comment_doc["id"])
        else:
            comment_doc["id"] = str(comment_doc["_id"])

        comment_doc["user_id"] = str(comment_doc["user_id"])
        comment_doc["post_id"] = str(comment_doc["post_id"])
        comment_doc["status"] = CommentStatus(comment_doc["status"])
        return CommentModel(**comment_doc)





