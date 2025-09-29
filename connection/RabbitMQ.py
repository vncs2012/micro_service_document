import os
import pika
import time
import json
import pika
import time
import logging
from dotenv import load_dotenv
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

class RabbitMQConnector:
    """
    Classe para gerenciar a conexão e operações do RabbitMQ.
    """
    def __init__(self):

        load_dotenv()
        self.host = os.getenv('RABBITMQ_HOST', 'localhost')
        self.port = int(os.getenv('RABBITMQ_PORT', 5672))
        self.user = os.getenv('RABBITMQ_USER', 'guest')
        self.password = os.getenv('RABBITMQ_PASSWORD', 'guest')
        self.virtual_host = os.getenv('RABBITMQ_VIRTUAL_HOST', '/')
        self.reconnect_attempts = int(os.getenv('RABBITMQ_TENTATIVAS_RECONEXAO', 5))
        self.reconnect_delay = int(os.getenv('RABBITMQ_ATRASO_RECONEXAO', 5))

        self.conexao = None
        self.canal = None
        self._connect()

    def _connect(self):
        credentials = pika.PlainCredentials(self.user, self.password)
        parameters = pika.ConnectionParameters(
            host=self.host,
            port=self.port,
            virtual_host=self.virtual_host,
            credentials=credentials,
            heartbeat=60
        )

        for attempt in range(self.reconnect_attempts):
            try:
                logger.info(f"Tentando conectar ao RabbitMQ ({attempt + 1}/{self.reconnect_attempts})...")
                self.connection = pika.BlockingConnection(parameters)
                self.channel = self.connection.channel()
                print(f"✅ Conectado ao RabbitMQ em {self.host}:{self.port}")
                return True
            except pika.exceptions.AMQPConnectionError as e:
                logger.error(f"Erro de conexão AMQP: {e}. Tentando novamente em {self.reconnect_delay}s...")
            except Exception as e:
                logger.error(f"Erro inesperado ao conectar: {e}. Tentando novamente em {self.reconnect_delay}s...")
            time.sleep(self.reconnect_delay)
        logger.warning("🚨 Esgotadas todas as tentativas de reconexão. Não foi possível conectar ao RabbitMQ.")
        return False

    def is_connected(self):
        return self.connection and self.connection.is_open and self.channel and self.channel.is_open

    def close_connection(self):
        if self.channel and self.channel.is_open:
            logger.info("Fechando canal do RabbitMQ.")
            self.channel.close()
        if self.connection and self.connection.is_open:
            logger.info("Fechando conexão com RabbitMQ.")
            self.connection.close()
        self.connection = None
        self.channel = None
        logger.info("Conexão com RabbitMQ fechada.")

    def declare_exchange(self, exchange_name, exchange_type='direct', durable=True, auto_delete=False):
        """
        Declara uma exchange no RabbitMQ.

        Args:
            exchange_name (str): O nome da exchange.
            exchange_type (str): O tipo da exchange ('direct', 'fanout', 'topic', 'headers').
            durable (bool): Se a exchange deve sobreviver a um restart do broker.
            auto_delete (bool): Se a exchange deve ser deletada quando não houver mais filas ligadas a ela.
        Returns:
            bool: True se a exchange foi declarada com sucesso, False caso contrário.
        """
        if not self.is_connected():
            logger.warning("Não conectado ao RabbitMQ. Falha ao declarar exchange.")
            return False
        try:
            self.channel.exchange_declare(
                exchange=exchange_name,
                exchange_type=exchange_type,
                durable=durable,
                auto_delete=auto_delete
            )
            logger.info(f"Exchange '{exchange_name}' do tipo '{exchange_type}' declarada com sucesso.")
            return True
        except Exception as e:
            logger.error(f"Erro ao declarar exchange '{exchange_name}': {e}")
            return False

    def declare_queue(self, queue_name, durable=True, auto_delete=False, exclusive=False):
        """
        Declara uma fila no RabbitMQ.

        Args:
            queue_name (str): O nome da fila.
            durable (bool): Se a fila deve sobreviver a um restart do broker.
            auto_delete (bool): Se a fila deve ser deletada quando o último consumidor for desconectado.
            exclusive (bool): Se a fila deve ser exclusiva para esta conexão e deletada quando a conexão fechar.
        Returns:
            pika.spec.Queue.DeclareOk: Objeto de resposta da declaração da fila.
        """
        if not self.is_connected():
            logger.warning("Não conectado ao RabbitMQ. Falha ao declarar fila.")
            return None
        try:
            result = self.channel.queue_declare(
                queue=queue_name,
                durable=durable,
                auto_delete=auto_delete,
                exclusive=exclusive
            )
            logger.info(f"Fila '{queue_name}' declarada com sucesso. Mensagens: {result.method.message_count}, Consumidores: {result.method.consumer_count}")
            return result
        except Exception as e:
            logger.error(f"Erro ao declarar fila '{queue_name}': {e}")
            return None

    def bind_queue(self, queue_name, exchange_name, routing_key=''):
        """
        Faz o binding de uma fila a uma exchange.

        Args:
            queue_name (str): O nome da fila.
            exchange_name (str): O nome da exchange.
            routing_key (str): A routing key para o binding (padrão: '').
        Returns:
            bool: True se o binding foi feito com sucesso, False caso contrário.
        """
        if not self.is_connected():
            logger.warning("Não conectado ao RabbitMQ. Falha ao fazer binding.")
            return False
        try:
            self.channel.queue_bind(
                queue=queue_name,
                exchange=exchange_name,
                routing_key=routing_key
            )
            logger.info(f"Fila '{queue_name}' ligada à exchange '{exchange_name}' com routing key '{routing_key}'.")
            return True
        except Exception as e:
            logger.error(f"Erro ao ligar fila '{queue_name}' à exchange '{exchange_name}': {e}")
            return False

    def publish_message(self, exchange, routing_key, message, properties=None, mandatory=False, immediate=False):
        """
        Publica uma mensagem em uma exchange.

        Args:
            exchange (str): O nome da exchange para onde a mensagem será enviada.
            routing_key (str): A routing key da mensagem.
            message (str or dict): O corpo da mensagem. Dicionários serão serializados para JSON.
            properties (pika.BasicProperties): Propriedades da mensagem (ex: delivery_mode para persistência).
                                                Ex: pika.BasicProperties(delivery_mode=pika.spec.PERSISTENT_DELIVERY_MODE)
            mandatory (bool): Se True, o broker retornará a mensagem ao publisher se ela não puder ser entregue a nenhuma fila.
            immediate (bool): Se True, o broker retornará a mensagem ao publisher se ela não puder ser entregue a nenhum consumidor imediatamente.
        Returns:
            bool: True se a mensagem foi publicada, False caso contrário.
        """
        if not self.is_connected():
            logger.warning("Não conectado ao RabbitMQ. Falha ao publicar mensagem.")
            return False
        try:
            if isinstance(message, dict):
                message_body = json.dumps(message)
                if not properties:
                    properties = pika.BasicProperties(content_type='application/json')
                elif not properties.content_type:
                    properties.content_type = 'application/json'
            else:
                message_body = str(message)
                if not properties:
                    properties = pika.BasicProperties(content_type='text/plain')
                elif not properties.content_type:
                    properties.content_type = 'text/plain'

            self.channel.basic_publish(
                exchange=exchange,
                routing_key=routing_key,
                body=message_body,
                properties=properties,
                mandatory=mandatory
            )
            logger.info(f"Mensagem publicada para exchange '{exchange}' com routing key '{routing_key}'.")
            return True
        except Exception as e:
            logger.error(f"Erro ao publicar mensagem: {e}")
            return False

    def start_consuming(self, queue_name, on_message_callback, auto_ack=True, prefetch_count=1):
        """
        Inicia o consumo de mensagens de uma fila.

        Args:
            queue_name (str): O nome da fila da qual consumir.
            on_message_callback (callable): Uma função de callback que será chamada para cada mensagem.
                                            A função deve ter a assinatura: def callback(ch, method, properties, body):
                                            onde ch é o canal, method contém metadados da entrega,
                                            properties são as propriedades da mensagem e body é o conteúdo da mensagem.
            auto_ack (bool): Se True, as mensagens serão automaticamente confirmadas após o consumo.
                             Se False, você deve confirmar manualmente usando ch.basic_ack(method.delivery_tag)
                             dentro do seu callback.
            prefetch_count (int): O número de mensagens que o RabbitMQ enviará para o consumidor por vez.
                                  Útil para controle de fluxo e balanceamento de carga.
        """
        if not self.is_connected():
            logger.warning("Não conectado ao RabbitMQ. Falha ao iniciar consumo.")
            return

        try:
            self.channel.basic_qos(prefetch_count=prefetch_count)

            self.channel.basic_consume(
                queue=queue_name,
                on_message_callback=on_message_callback,
                auto_ack=auto_ack
            )
            logger.info(f"Iniciando consumo da fila '{queue_name}'. Pressione CTRL+C para sair.")
            self.channel.start_consuming()
        except KeyboardInterrupt:
            logger.info("Consumo interrompido pelo usuário.")
        except pika.exceptions.AMQPConnectionError as e:
            logger.error(f"Conexão AMQP perdida durante o consumo: {e}. Tentando reconectar e reiniciar consumo...")
            self.close_connection()
            if self._connect(): 
                self.start_consuming(queue_name, on_message_callback, auto_ack, prefetch_count) # Reinicia o consumo
        except Exception as e:
            logger.error(f"Erro inesperado durante o consumo: {e}")
        finally:
            self.close_connection()

    def fechar(self):
        """Fecha o canal e a conexão de forma segura."""
        if self.canal and self.canal.is_open:
            self.canal.close()
            print("Canal RabbitMQ fechado.")
        if self.conexao and self.conexao.is_open:
            self.conexao.close()
            print("🔌 Conexão RabbitMQ fechada.")

    def __enter__(self):
        """
        Permite usar a classe com a instrução 'with'.
        """
        if not self.is_connected():
            self._connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """
        Garante que a conexão seja fechada ao sair do bloco 'with'.
        """
        if exc_type:
            logger.error(f"Exceção ocorrida no bloco 'with': {exc_val}", exc_info=(exc_type, exc_val, exc_tb))
        self.close_connection()
    