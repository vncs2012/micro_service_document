from sqlalchemy.orm import sessionmaker,scoped_session
from sqlalchemy.pool import NullPool
from sqlalchemy import create_engine
from dotenv import load_dotenv
import os

class DBPostgresHandler:
    _db = None
    __connection_string = None
    __engine = None

    def __new__(cls):
        if cls._db is None: 
            cls._db = super().__new__(cls)
            load_dotenv()
            cls._db.__setup_database()
        return cls._db

    def __setup_database(self):
        self.__connection_string = os.environ.get("DATABASE_URL", "./db.sqlite3")
        self.__engine = self.__create_database_engine()

    def __create_database_engine(self):
        engine = create_engine(self.__connection_string, poolclass=NullPool, pool_recycle=15, future=True)
        return engine
    
    def get_engine(self):
        return self.__engine

    def __enter__(self):
        self.session_maker = scoped_session(sessionmaker(bind=self.__engine, autoflush=True))
        self.session = self.session_maker() 
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        try:
            if exc_type is not None: 
                self.session.rollback()  
            else:
                self.session.commit() 
        finally:
            self.session.close()
            self.session_maker.remove()
    
    def save(self, inserir):
        try:
            self.session.add(inserir)
            self.session.commit()
        except Exception as e:
            self.session.rollback()
            raise e

    def save_all(self, inserir):
        try:
            self.session.add_all(inserir)
            self.session.commit()
        except Exception as e:
            self.session.rollback()

    def save_sem_refresh(self, inserir):
        try:
            self.session.add(inserir)
            self.session.commit()
        except Exception as e:
            self.session.rollback()

    def save_flush(self, inserir):
        try:
            self.session.add(inserir)
            self.session.flush()
        except Exception as e:
            self.session.rollback()

    def nova_session(self):
        session_maker = scoped_session(sessionmaker(bind=self.__engine, autoflush=True))
        self.session = session_maker()
        return self

    def fecha_session(self):
        self.session.close()