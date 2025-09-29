from sqlalchemy import Column, Integer, String, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func

Base = declarative_base()

class Document(Base):
    __tablename__ = "document"
    
    id = Column(Integer, primary_key=True)
    type = Column(String, index=True)
    pass_key = Column(String, index=True)  
    content = Column(JSON)
    status = Column(String, default="active")
    signature = Column(String)
    created_at = Column(String, default=func.now())
    modified_at = Column(String, default=func.now(), onupdate=func.now())
    modified_by = Column(String)
    hash = Column(String)
    url_validation = Column(String)
    version = Column(String, default="1.0")
    validity = Column(String, default="valid")
    additional_info = Column(JSON)