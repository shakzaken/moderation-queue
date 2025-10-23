from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorClient
import logging

from pymongo.asynchronous.collection import ReturnDocument


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

MONGO_URI = "mongodb://localhost:27017"
DB_NAME = "modqueue"
COLLECTION_NAME = "comments"

class MongoService:

    def __init__(self):
        self._client = AsyncIOMotorClient(MONGO_URI)
        self._col = self._client[DB_NAME][COLLECTION_NAME]
        logger.info("AsyncMongoService connected to %s.%s", DB_NAME, COLLECTION_NAME)

    async def update_comment(self,comment: dict,key:str):
        object_id = ObjectId(key)
        updated_comment = await self._col.find_one_and_update(
            {"_id":object_id},
            {"$set":comment},
            return_document=ReturnDocument.AFTER
        )
        return updated_comment

