from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import asc, desc
from typing import Optional, List
from src.models import Item
from src.schemas import ItemCreate, ItemUpdate


async def create_item(db: AsyncSession, item: ItemCreate, owner_id: int) -> Item:
    """Create a new item in database."""
    db_item = Item(**item.model_dump(), owner_id=owner_id)
    db.add(db_item)
    await db.commit()
    await db.refresh(db_item)
    return db_item


async def get_items(
    db: AsyncSession,
    skip: int = 0,
    limit: int = 10,
    search_name: Optional[str] = None,
    owner_id: Optional[int] = None,
    sort_by: str = "id",
    sort_order: str = "asc"
) -> List[Item]:
    """Retrieve items with pagination, search, sorting, and filtering"""
    stmt = select(Item)

    if search_name:
        stmt = stmt.where(Item.name.icontains(search_name))
    if owner_id is not None:
        stmt = stmt.where(Item.owner_id == owner_id)

    sort_column = getattr(Item, sort_by, Item.id)
    if sort_order == "desc":
        stmt = stmt.order_by(desc(sort_column))
    else:
        stmt = stmt.order_by(asc(sort_column))

    stmt = stmt.offset(skip).limit(limit)
    
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def get_item(db: AsyncSession, item_id: int) -> Optional[Item]:
    """Retrieve a single item by ID."""
    result = await db.execute(select(Item).where(Item.id == item_id))
    return result.scalars().first()


async def update_item(db: AsyncSession, db_item: Item, item_update: ItemUpdate) -> Item:
    """Update an existing item."""
    for key, value in item_update.model_dump().items():
        setattr(db_item, key, value)
    await db.commit()
    await db.refresh(db_item)
    return db_item


async def delete_item(db: AsyncSession, db_item: Item) -> None:
    """Delete an item."""
    await db.delete(db_item)
    await db.commit()
