from fastapi import Depends

from src.posts_api.queue.comments_producer import CommentsProducer
from src.posts_api.queue.kafka_producer_service import KafkaProducerService


kafka_producer_service = KafkaProducerService()

def get_kafka_producer_service():
    return  kafka_producer_service


def get_comments_producer(kafka_producer: KafkaProducerService = Depends(get_kafka_producer_service)):
    return CommentsProducer(kafka_producer)