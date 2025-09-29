from abc import ABC, abstractmethod
from typing import Any, Dict, List
from models.document import Document


class IDocumentoRepository(ABC):
    @abstractmethod
    def insert(self, documents: Document) -> None:
        pass

    @abstractmethod
    def find_by_schema_and_pass(self, schema: str, pass_: str) -> List[Dict[str, Any]]:
        pass

    @abstractmethod
    def count_by_schema(self, schema: str) -> int:
        pass