from typing import List
from pydantic import BaseModel

class PostModel(BaseModel):
    id: str
    title: str
    body: str
    tags : List[str]
    user_id: str

class PostCreate(BaseModel):
    title: str
    body: str
    tags: List[str] = None



