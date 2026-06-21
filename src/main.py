from fastapi import FastAPI, Depends, HTTPException, Header, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from src import schemas, crud
from src.database import get_db


app = FastAPI(title="Async CRUD with Ownership Validation")


def get_current_user_id(x_user_id: int = Header(..., description="Simulates auth. Pass user ID here.")) -> int:
    """Mock authentication dependency."""
    return x_user_id


@app.post("/items/", response_model=schemas.Item, status_code=status.HTTP_201_CREATED)
async def create_item(
    item: schemas.ItemCreate,
    db: AsyncSession = Depends(get_db),
    current_user_id: int = Depends(get_current_user_id)
):
    """Endpoint to create an item. Binds to current user"""
    return await crud.create_item(db=db, item=item, owner_id=current_user_id)


@app.get("/items/", response_model=List[schemas.Item])
async def read_items(
    skip: int = Query(0, ge=0, description="Pagination offset"),
    limit: int = Query(10, ge=1, le=100, description="Pagination limit"),
    search: Optional[str] = Query(None, description="Search by name"),
    owner_id: Optional[int] = Query(None, description="Filter by owner ID"),
    sort_by: str = Query("id", pattern="^(id|name|owner_id)$", description="Sort field"),
    sort_order: str = Query("asc", pattern="^(asc|desc)$", description="Sort order"),
    db: AsyncSession = Depends(get_db)
):
    """Endpoint to list items with complex query capabilities"""
    return await crud.get_items(db, skip, limit, search, owner_id, sort_by, sort_order)


@app.put("/items/{item_id}", response_model=schemas.Item)
async def update_item(
    item_id: int,
    item_update: schemas.ItemUpdate,
    db: AsyncSession = Depends(get_db),
    current_user_id: int = Depends(get_current_user_id)
):
    """Endpoint to update an item. Ownership required"""
    db_item = await crud.get_item(db, item_id)
    if not db_item:
        raise HTTPException(status_code=404, detail="Item not found")
    if db_item.owner_id != current_user_id:
        raise HTTPException(status_code=403, detail="Not authorized to edit this item")
    return await crud.update_item(db, db_item, item_update)


@app.delete("/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_item(
    item_id: int,
    db: AsyncSession = Depends(get_db),
    current_user_id: int = Depends(get_current_user_id)
):
    """Endpoint to delete an item. Ownership required"""
    db_item = await crud.get_item(db, item_id)
    if not db_item:
        raise HTTPException(status_code=404, detail="Item not found")
    if db_item.owner_id != current_user_id:
        raise HTTPException(status_code=403, detail="Not authorized to delete this item")
    await crud.delete_item(db, db_item)
    