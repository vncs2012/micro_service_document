import os
import json
import redis
import logging
from dotenv import load_dotenv

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

class Redis:
    """
        Uma classe gerenciadora para interagir com o Redis
    """
    _instancia = None

    def __new__(cls, *args, **kwargs):
        if not cls._instancia:
            cls._instancia = super(Redis, cls).__new__(cls, *args, **kwargs)
        return cls._instancia

    def __init__(self):
        if hasattr(self, 'cliente') and self.cliente is not None:
            return
            
        load_dotenv()

        host = os.getenv('REDIS_HOST', 'localhost')
        porta = int(os.getenv('REDIS_PORT', 6379))
        banco_dados = int(os.getenv('REDIS_DB', 0))
        senha = os.getenv('REDIS_PASSWORD') or None

        self.cliente = None
        try:
            self.cliente = redis.Redis(
                host=host,
                port=porta,
                db=banco_dados,
                password=senha,
                decode_responses=True
            )
            self.cliente.ping()
            logger.info(f"✅ Conectado ao Redis em {host}:{porta}")
        except redis.exceptions.ConnectionError as erro:
            logger.error(f"❌ Erro ao conectar com o Redis: {erro}")
            self.cliente = None

    def esta_conectado(self):
        """Verifica se o cliente está conectado."""
        return self.cliente is not None

    def salvar_valor(self, chave: str, valor, segundos_expiracao: int = None):
        """Define um valor para uma chave (SET/SETEX)."""
        if not self.esta_conectado(): return
        
        if isinstance(valor, (dict, list)):
            valor = json.dumps(valor)

        if segundos_expiracao:
            self.cliente.setex(chave, segundos_expiracao, valor)
        else:
            self.cliente.set(chave, valor)
        logger.info(f"SET: Chave '{chave}' definida.")

    def obter_valor(self, chave: str):
        """Obtém o valor de uma chave (GET)."""
        if not self.esta_conectado(): return None
        
        valor = self.cliente.get(chave)
        if valor:
            try:
                return json.loads(valor)
            except json.JSONDecodeError:
                return valor
        return None

    def salvar_campo_hash(self, chave_pai: str, campo: str, valor):
        """Define o valor de um campo específico dentro de um Hash (HSET)."""
        if not self.esta_conectado(): return
        
        if isinstance(valor, (dict, list)):
            valor = json.dumps(valor)
        
        self.cliente.hset(chave_pai, campo, valor)
        logger.info(f"HSET: Campo '{campo}' definido no hash '{chave_pai}'.")

    def obter_campo_hash(self, chave_pai: str, campo: str):
        """Obtém o valor de um campo específico dentro de um Hash (HGET)."""
        if not self.esta_conectado(): return None

        valor = self.cliente.hget(chave_pai, campo)
        if valor:
            try:
                return json.loads(valor)
            except json.JSONDecodeError:
                return valor
        return None

    def deletar_chaves(self, *chaves: str):
        """Deleta uma ou mais chaves."""
        if not self.esta_conectado() or not chaves: return 0
            
        num_deletadas = self.cliente.delete(*chaves)
        logger.info(f"DELETE: {num_deletadas} chave(s) removida(s).")
        return num_deletadas

    def adicionar_na_lista(self, chave: str, *valores):
        """Adiciona um ou mais valores ao final de uma lista (RPUSH)."""
        if not self.esta_conectado(): return
        return self.cliente.rpush(chave, *valores)

    def obter_lista(self, chave: str, inicio: int = 0, fim: int = -1):
        """Obtém um intervalo de elementos de uma lista (LRANGE)."""
        if not self.esta_conectado(): return
        return self.cliente.lrange(chave, inicio, fim)

    def fechar_conexao(self):
        """Fecha a conexão com o Redis."""
        if self.esta_conectado():
            self.cliente.close()
            logger.info("🔌 Conexão com o Redis fechada.")
