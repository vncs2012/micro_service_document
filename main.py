import logging
from connection.RabbitMQ import RabbitMQConnector
from consumer.document_consumer import DocumentConsumer

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

if __name__ == "__main__":
    with RabbitMQConnector() as rmq:
        
        document = DocumentConsumer(rmq)
        data =  document.start()
