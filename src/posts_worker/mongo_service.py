from motor.motor_asyncio import AsyncIOMotorClient
import logging

from pymongo.asynchronous.collection import ReturnDocument

from src.common.comment_model import CommentMongoDict

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MongoService:

    def __init__(self,uri: str, db_name: str, collection_name: str):
        self._client = AsyncIOMotorClient(uri)
        self._col = self._client[db_name][collection_name]
        logger.info("AsyncMongoService connected to %s.%s", db_name, collection_name)

    async def update_comment(self,comment: dict):

        updated_comment = await self._col.find_one_and_update(
            {"_id":comment["_id"]},
            {"$set":comment},
            return_document=ReturnDocument.AFTER
        )
        return updated_comment
