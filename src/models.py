from sqlalchemy import Column, Integer, String
from src.database import Base


class Item(Base):
    """Item model with ownership"""
    __tablename__ = "items"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    description = Column(String, index=True, nullable=True)
    owner_id = Column(Integer, index=True)
    