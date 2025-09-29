from connection.mongodb import MongoDBConnectionHandler
from .IDocument_repository import IDocumentoRepository
from models.document import Document
from typing import Any, Dict, List

class MongoDBRepository(IDocumentoRepository):
    def __init__(self, collection: str):
        self.client:MongoDBConnectionHandler = MongoDBConnectionHandler()
        self._collection = collection
        
    def insert(self, documents: dict[Document]) -> bool:
        uuid = self.client.save(documents, self._collection)
        return True if uuid else False

    def find_by_schema_and_pass(self, schema: str, pass_: str) -> List[Dict[str, Any]]:
        pass

    def count_by_schema(self, schema: str) -> int:
        pass