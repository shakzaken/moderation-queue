from fastapi import FastAPI
from src.posts_api.routers.posts_router import router as posts_router

app = FastAPI()

app.include_router(posts_router, prefix="/posts")

@app.get("/")
def read_root():
    return {"message": "Welcome to the Posts API"}
