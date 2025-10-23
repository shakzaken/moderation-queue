import logging
import sys
from contextlib import asynccontextmanager

from fastapi import FastAPI

from src.posts_api.deps.queue import kafka_producer_service
from src.posts_api.routers.comments_router import router as comments_router
from src.posts_api.routers.posts_router import router as posts_router
from src.posts_api.routers.auth_router import router as auth_router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    stream=sys.stdout,
)

# optional: make noisy libraries less verbose
logging.getLogger("uvicorn").setLevel(logging.INFO)
logging.getLogger("aiokafka").setLevel(logging.INFO)




@asynccontextmanager
async def lifespan(app: FastAPI):
    await kafka_producer_service.start()
    try:
        yield
    finally:
        await kafka_producer_service.stop()


app = FastAPI(lifespan=lifespan)

app.include_router(posts_router, prefix="/posts")
app.include_router(auth_router, prefix="/auth")
app.include_router(comments_router)
