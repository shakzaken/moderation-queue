from enum import StrEnum
from typing import TypedDict

from bson import ObjectId
from pydantic import BaseModel, Field, validator, field_validator


class CommentStatus(StrEnum):
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"

class CommentMongoDict(TypedDict):
    _id: ObjectId
    post_id: ObjectId
    user_id: ObjectId
    content: str
    status: str

class CommentQueueDict(BaseModel):
    id: str
    post_id: str
    user_id: str
    content: str
    status: str

    @field_validator("id", "post_id", "user_id")
    def mongoid_validation(cls, objid: str) -> str:
        try:
            ObjectId(objid)
        except Exception:
            raise ValueError("must be a valid MongoDB objectId hex string")
        return objid

    @field_validator("status")
    def validate_status(cls,val: str):
        try:
            CommentStatus(val)
        except Exception:
            raise ValueError("status is invalid")
        return val





class CommentModel(BaseModel):
    id: str
    post_id: str
    user_id: str
    content: str
    status: CommentStatus




    def to_mongo(self) -> CommentMongoDict:

        return CommentMongoDict(
            id= ObjectId(self.id),
            post_id= ObjectId(self.post_id),
            user_id= ObjectId(self.user_id),
            content = self.content,
            status = self.status
        )
        return comment_dict

    @classmethod
    def from_mongo_dict(cls,mongo_dict: CommentMongoDict) -> "CommentModel":
        return cls(
            id= str(mongo_dict["id"]),
            post_id= str(mongo_dict["post_id"]),
            user_id= str(mongo_dict["user_id"]),
            status = CommentStatus(mongo_dict["status"]),
            content = mongo_dict["content"],
        )


class CommentCreate(BaseModel):
    content: str
    status: CommentStatus = CommentStatus.PENDING