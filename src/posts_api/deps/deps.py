from src.posts_api.deps.queue import get_comments_producer
from src.posts_api.queue.comments_producer import CommentsProducer
from src.posts_api.repositories.posts_repository import PostRepository
from src.posts_api.services.comments_service import CommentsService
from src.posts_api.services.posts_service import PostService
from src.posts_api.services.auth_service import AuthService
from src.posts_api.services.users_service import UsersService
from src.posts_api.repositories.users_repository import UsersRepository
from src.posts_api.repositories.comments_repository import CommentsRepository

from fastapi import Depends, HTTPException, status, Request
import motor.motor_asyncio



SECRET_KEY = "your_secret_key_here"  # Use the same key as in AuthService
ALGORITHM = "HS256"

# Export get_post_service for use in routers


def get_post_repository():
    return PostRepository()


def get_post_service(repository: PostRepository = Depends(get_post_repository)):
    return PostService(repository)


def get_users_repository():
    return UsersRepository()


def get_auth_service():
    return AuthService()


def get_users_service(repository: UsersRepository = Depends(get_users_repository), auth_service: AuthService = Depends(get_auth_service)):
    return UsersService(repository, auth_service)


def get_comments_repository():
    return CommentsRepository()

def get_comments_service(repository: CommentsRepository = Depends(get_comments_repository),
                         comments_producer: CommentsProducer = Depends(get_comments_producer)):
    return CommentsService(repository,comments_producer)

MONGO_URI = "mongodb://localhost:27017"
DB_NAME = "modqueue"

client = motor.motor_asyncio.AsyncIOMotorClient(MONGO_URI)
db = client[DB_NAME]

