import logging
from enum import Enum
from typing import Any, Optional

from src.common.comment_model import CommentModel
from src.posts_api.queue.kafka_producer_service import KafkaProducerService
from src.common.kafka_topics import Topic

logger = logging.getLogger(__name__)

class CommentsProducer:
    def __init__(self, kafka_producer: KafkaProducerService):
        self.kafka_producer = kafka_producer


    async def comment_created(self, comment: CommentModel) -> Any:
        try:
            dict_comment = comment.model_dump()
            # convert Enum to its value if needed
            status = dict_comment.get("status")
            if isinstance(status, Enum):
                dict_comment["status"] = status.value

            # use comment id as key if available so related messages route to same partition
            key: Optional[str] = dict_comment.get("id")

            metadata = await self.kafka_producer.send(Topic.COMMENT_CREATED.value, dict_comment, key=key)
            logger.info("Published %s for comment id=%s partition=%s offset=%s", Topic.COMMENT_CREATED, key, getattr(metadata, 'partition', None), getattr(metadata, 'offset', None))
            return metadata
        except Exception:
            logger.exception("Failed to publish comment to queue, id=%s", getattr(comment, "id", None))
            raise
