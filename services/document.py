
from types import SimpleNamespace
from repositories.IDocument_repository import IDocumentoRepository

class DocumentService:
    def __init__(self, data: SimpleNamespace, repository: IDocumentoRepository):
        self._data = data
        self._repository = repository

    def execute(self):
        return self._repository.insert(self._data)

    