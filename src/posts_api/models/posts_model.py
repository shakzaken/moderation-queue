from typing import List
from pydantic import BaseModel

class PostModel(BaseModel):
    id: str
    title: str
    body: str
    tags : List[str]

class PostCreate(BaseModel):
    title: str
    body: str
    tags: List[str] = None



