from pydantic import BaseModel
from typing import Optional


class ItemBase(BaseModel):
    """Base item schema."""
    name: str
    description: Optional[str] = None


class ItemCreate(ItemBase):
    """Schema for item creation"""
    pass


class ItemUpdate(ItemBase):
    """Schema for item update"""
    pass


class Item(ItemBase):
    """Schema for item response"""
    id: int
    owner_id: int

    class Config:
        from_attributes = True
