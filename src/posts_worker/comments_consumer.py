import asyncio
import json
import logging

from aiokafka import AIOKafkaConsumer, ConsumerRecord
from bson import ObjectId
from pydantic import ValidationError

from src.common.comment_model import CommentStatus, CommentQueueDict
from src.common.kafka_topics import Topic
from src.posts_worker.mongo_service import MongoService

logger = logging.getLogger("kafka-worker")

TOPIC_NAME = Topic.COMMENT_CREATED
BOOTSTRAP_SERVERS = "localhost:9092"
GROUP_ID = "my-group"



class CommentsConsumer:

    def __init__(self, mongo_service: MongoService, max_concurrency: int = 100):
        self.consumer = AIOKafkaConsumer(
            TOPIC_NAME,
            bootstrap_servers=BOOTSTRAP_SERVERS,
            group_id=GROUP_ID,
            enable_auto_commit=True,  # fine if each msg is independent
            value_deserializer=lambda v: json.loads(v.decode("utf-8")) if v is not None else None,
            key_deserializer=lambda k: k.decode("utf-8") if k is not None else None,
        )
        self._mongo_service = mongo_service
        # Concurrency control
        self._semaphore = asyncio.Semaphore(max_concurrency)
        # Track pending tasks for graceful shutdown
        self._pending_tasks: set[asyncio.Task] = set()


    async def start(self):
        await self.consumer.start()
        logger.info("Kafka consumer started, listening for messages...")

        try:
            async for msg in self.consumer:
                # Bound concurrency and track tasks
                task = asyncio.create_task(self._handle_message(msg))
                self._pending_tasks.add(task)
                task.add_done_callback(self._pending_tasks.discard)
        except Exception as e:
            logger.exception("Error in consumer loop: %s", e)
        finally:
            await self.consumer.stop()
            logger.info("Consumer stopped.")
            # Wait for pending tasks to finish gracefully
            if self._pending_tasks:
                logger.info("Waiting for %d pending tasks to finish...", len(self._pending_tasks))
                await asyncio.gather(*self._pending_tasks, return_exceptions=True)
                logger.info("All pending tasks finished.")

    async def _handle_message(self, msg: ConsumerRecord):
        """Wrapper that applies concurrency control via semaphore."""
        async with self._semaphore:
            await self.process_message(msg)

    async def process_message(self, msg: ConsumerRecord):
        """
        Process a single Kafka message.
        - Validates payload with Pydantic
        - Updates MongoDB when status==PENDING
        - Logs all errors with full context
        """
        msg_meta = f"{msg.topic}:{msg.partition}:{msg.offset}"

        try:
            # Handle None value early
            if msg.value is None:
                logger.warning("Empty message value at %s, key=%s", msg_meta, msg.key)
                return

            # Validate with Pydantic for type safety and field validation
            try:
                comment = CommentQueueDict.model_validate(msg.value)
            except ValidationError as e:
                logger.warning("Invalid comment payload at %s key=%s: %s", msg_meta, msg.key, e)
                return

            # Use key from Kafka message or fall back to payload id
            key = msg.key or comment.id

            # Only process PENDING comments
            if comment.status != CommentStatus.PENDING.value:
                logger.debug("Skipping non-pending comment %s at %s (status=%s)", key, msg_meta, comment.status)
                return

            # Update comment status to APPROVED
            updated_comment_data = {"status": CommentStatus.APPROVED.value}

            try:
                updated = await self._mongo_service.update_comment(updated_comment_data, key)

                if updated is None:
                    logger.warning("No document found for comment id=%s at %s", key, msg_meta)
                else:
                    logger.info("Updated comment %s at %s: status=%s", key, msg_meta, updated.get("status"))

            except Exception:
                logger.exception("DB update failed for comment %s at %s", key, msg_meta)

        except Exception:
            # Catch-all to prevent task crash from stopping consumer
            logger.exception("Unhandled error processing message at %s key=%s", msg_meta, getattr(msg, "key", None))




