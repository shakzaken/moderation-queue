import asyncio


from src.posts_worker.comments_consumer import CommentsConsumer
from src.posts_worker.mongo_service import MongoService



async def start_up():

    mongo_service = MongoService()
    consumer = CommentsConsumer(mongo_service)
    await consumer.start()


def main():
    asyncio.run(start_up())


if __name__ == "__main__":
    main()

