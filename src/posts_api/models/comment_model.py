from enum import StrEnum

from pydantic import BaseModel


class CommentStatus(StrEnum):
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"

class CommentModel(BaseModel):
    id: str
    post_id: str
    user_id: str
    content: str
    status: CommentStatus

class CommentCreate(BaseModel):
    content: str
    status: CommentStatus = CommentStatus.PENDING