from pymongo import MongoClient
from pymongo.database import Database
from dotenv import load_dotenv
import os

class MongoDBConnectionHandler:
    _db = None
    __connection_string = None
    __client = None
    __database = None

    def __new__(cls):
        if cls._db is None:
            cls._db = super().__new__(cls)
            load_dotenv()
            cls._db.__setup_database()
        return cls._db

    def __setup_database(self):
        self.__connection_string = os.environ.get("MONGODB_URL", "mongodb://localhost:27017/")
        self.__client = MongoClient(self.__connection_string)
        db_name = os.environ.get("MONGODB_DATABASE", "default_db")
        self.__database = self.__client[db_name]

    def get_client(self):
        return self.__client

    def get_database(self):
        return self.__database

    def __enter__(self):
        # MongoDB sessions are optional; using for transaction-like behavior if needed
        self.session = self.__client.start_session()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.session.end_session()

    def save(self, document, collection_name):
        try:
            collection = self.__database[collection_name]
            result = collection.insert_one(document)
            return result.inserted_id
        except Exception as e:
            raise e

    def save_all(self, documents, collection_name):
        try:
            collection = self.__database[collection_name]
            result = collection.insert_many(documents)
            return result.inserted_ids
        except Exception as e:
            raise e

    def update_one(self, filter_doc, update_doc, collection_name):
        try:
            collection = self.__database[collection_name]
            result = collection.update_one(filter_doc, update_doc)
            return result.modified_count
        except Exception as e:
            raise e

    def update_many(self, filter_doc, update_doc, collection_name):
        try:
            collection = self.__database[collection_name]
            result = collection.update_many(filter_doc, update_doc)
            return result.modified_count
        except Exception as e:
            raise e

    def find_one(self, filter_doc, collection_name):
        try:
            collection = self.__database[collection_name]
            return collection.find_one(filter_doc)
        except Exception as e:
            raise e

    def find(self, filter_doc, collection_name):
        try:
            collection = self.__database[collection_name]
            return list(collection.find(filter_doc))
        except Exception as e:
            raise e
