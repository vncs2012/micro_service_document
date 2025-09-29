
import json
import logging
from services.document import DocumentService
from connection.RabbitMQ import RabbitMQConnector
from repositories.mongo_repository import MongoDBRepository
from repositories.postgres_repository import PostgresDBRepository
from models.document import Document

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

class DocumentConsumer:

    def __init__(self, rabbitmq_connector):
        self.rabbitmq_connector: RabbitMQConnector = rabbitmq_connector
        self.queue_name = 'document_queue'

    def _process_data(self, ch, method, properties, body):
        logger.info(f"🔌 inicio processamento {body}")
        data:Document = json.loads(body)
        if not self._process_signature_valid(data["signature"]):
            ch.basic_ack(delivery_tag=method.delivery_tag)
            logger.error(f"❌ {data['signature']} assinatura inválida")
            return
        
        # repository = MongoDBRepository(data["pass_key"])
        repository = PostgresDBRepository()
        document = DocumentService(data, repository)
        bo_return = document.execute()
        ch.basic_ack(delivery_tag=method.delivery_tag) if bo_return else None
        logger.info(f"✅ Processdo {data['signature']} - assinatura válida, type {data['type']}") if bo_return else logger.info(f"❌ Falha ao processar {data.signature}")
    
    def _process_type_document(self):
        pass

    def _process_signature_valid(self, signature: str) -> bool:
        return True

    def start(self, auto_ack=False, prefetch_count=1):
        if not self.rabbitmq_connector.is_connected():
            logger.error("RabbitMQConnector não está conectado. Impossível iniciar o consumidor.")
            return

        logger.info(f"Consumidor '{self.__class__.__name__}' iniciando escuta na fila '{self.queue_name}'.")

        self.rabbitmq_connector.declare_queue(queue_name=self.queue_name, durable=True)

        self.rabbitmq_connector.start_consuming(
            queue_name=self.queue_name,
            on_message_callback=self._process_data,
            auto_ack=auto_ack,
            prefetch_count=prefetch_count
        )
