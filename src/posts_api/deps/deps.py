from src.posts_api.repositories.posts_repository import PostRepository
from src.posts_api.services.posts_service import PostService
from fastapi import Depends

def get_post_repository():
    return PostRepository()

def get_post_service(repository: PostRepository = Depends(get_post_repository)):
    return PostService(repository)
# Export get_post_service for use in routers
import motor.motor_asyncio

MONGO_URI = "mongodb://localhost:27017"
DB_NAME = "modqueue"

client = motor.motor_asyncio.AsyncIOMotorClient(MONGO_URI)
db = client[DB_NAME]

