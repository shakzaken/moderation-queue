import json
import logging
from typing import Optional, Any

from aiokafka import AIOKafkaProducer


logger = logging.getLogger(__name__)
KAFKA_BOOTSTRAP_SERVERS = "localhost:9092"


class KafkaProducerService:
    def __init__(self):
        self._producer: AIOKafkaProducer| None = None

    async def start(self):
        try:
            self._producer = AIOKafkaProducer(
                bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS,
                value_serializer= lambda v: json.dumps(v).encode("utf-8"),
                key_serializer= lambda k: k.encode("utf-8") if isinstance(k,str) else k,
            )
            await self._producer.start()
            logger.info("Kafka producer started")
        except Exception:
            logger.exception("Failed to start Kafka producer")
            raise

    async def stop(self):
        if self._producer:
            try:
                await self._producer.stop()
                logger.info("Kafka producer stopped")
            except Exception:
                logger.exception("Failed to stop Kafka producer")
                raise

    async def send(self, topic: str, value: dict, key: Optional[str] = None) -> Any:
        """Send a message and wait for delivery. Returns delivery metadata."""
        if not self._producer:
            raise RuntimeError("Producer not started")
        try:
            # use send_and_wait to surface delivery errors
            metadata = await self._producer.send_and_wait(topic, value=value, key=key)
            logger.debug("Sent message to %s partition=%s offset=%s", topic, getattr(metadata, "partition", None), getattr(metadata, "offset", None))
            return metadata
        except Exception:
            logger.exception("Failed to send message to topic %s", topic)
            raise
