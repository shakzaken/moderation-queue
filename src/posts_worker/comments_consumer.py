import asyncio
import json
import logging

from aiokafka import AIOKafkaConsumer, ConsumerRecord
from bson import ObjectId

from src.common.comment_model import CommentStatus, CommentQueueDict, CommentMongoDict
from src.common.kafka_topics import Topic
from src.posts_worker.mongo_service import MongoService

logger = logging.getLogger("kafka-worker")

TOPIC_NAME = Topic.COMMENT_CREATED
BOOTSTRAP_SERVERS = "localhost:9092"
GROUP_ID = "my-group"



class CommentsConsumer:

    def __init__(self,mongo_service: MongoService):
        self.consumer = AIOKafkaConsumer(
            "comment.created",
            bootstrap_servers=BOOTSTRAP_SERVERS,
            group_id=GROUP_ID,
            enable_auto_commit=True,  # fine if each msg is independent
            value_deserializer=lambda v: json.loads(v.decode("utf-8")) if v is not None else None,
            key_deserializer=lambda k: k.decode("utf-8") if k is not None else None,
        )
        self._mongo_service = mongo_service


    async def start(self):
        await self.consumer.start()
        logger.info("Kafka consumer started, listening for messages...")

        try:
            async for msg in self.consumer:
                # Fire and forget – no need to await (high concurrency)
                asyncio.create_task(self.process_message(msg))
        except Exception as e:
            logger.error(f"Error in consumer: {e}")
        finally:
            await self.consumer.stop()
            logger.info("Consumer stopped.")

    async def process_message(self,msg: ConsumerRecord[str,CommentQueueDict]):
        comment = msg.value

        if not self.validate_comment(msg.value,msg.key):
            logger.warning(f"failed to process message {msg.key}")
            return

        if comment.get("status") == CommentStatus.PENDING.value:
            updated_comment : dict = {
                "status": CommentStatus.APPROVED.value
            }
            try:
                update_comment = await self._mongo_service.update_comment(updated_comment,msg.key)
                logger.info(f"updating comment {update_comment} successfully")
            except Exception:
                logger.exception(f"Failed to update comment {comment["id"]} on db")



    def validate_comment(self,comment: CommentQueueDict,key: str) -> bool:
        try:
            ObjectId(key)
        except Exception:
            logger.exception(f"comment id {comment["id"]} is not a valid mongodb id")
            return False

        try:
            CommentStatus(comment["status"])
        except Exception:
            logger.exception(f"comment status {comment["status"]}  is invalid")
            return False
        return True




