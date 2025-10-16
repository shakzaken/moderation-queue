from fastapi import FastAPI

from src.posts_api.routers.comments_router import router as comments_router
from src.posts_api.routers.posts_router import router as posts_router
from src.posts_api.routers.auth_router import router as auth_router
app = FastAPI()

app.include_router(posts_router, prefix="/posts")
app.include_router(auth_router, prefix="/auth")
app.include_router(comments_router)

@app.get("/")
def read_root():
    return {"message": "Welcome to the Posts API"}
