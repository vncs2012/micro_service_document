from .IDocument_repository import IDocumentoRepository
from connection.postgres import DBPostgresHandler
from models.document import Document
from typing import Any, Dict, List

class PostgresDBRepository(IDocumentoRepository):
    def __init__(self):
        self._db:DBPostgresHandler = DBPostgresHandler()
        self._db.nova_session()

    def insert(self, documents: dict[Document]) -> bool:
        doc = Document(**documents)
        self._db.save(doc)
        return True if doc.id else False

    def find_by_schema_and_pass(self, schema: str, pass_: str) -> List[Dict[str, Any]]:
        pass

    def count_by_schema(self, schema: str) -> int:
        pass