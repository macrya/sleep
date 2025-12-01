"""
Categories Router
Manage transaction categories
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel

from shared.config.database import get_db
from shared.models.transaction import Category

router = APIRouter()

class CategoryCreate(BaseModel):
    business_id: Optional[str] = None
    name: str
    type: str  # income or expense
    parent_id: Optional[str] = None
    description: Optional[str] = None
    icon: Optional[str] = None
    color: Optional[str] = None

class CategoryResponse(BaseModel):
    id: str
    business_id: Optional[str]
    name: str
    type: str
    parent_id: Optional[str]
    description: Optional[str]
    icon: Optional[str]
    color: Optional[str]
    is_system: bool
    is_active: bool

    class Config:
        from_attributes = True

@router.post("/", response_model=CategoryResponse, status_code=status.HTTP_201_CREATED)
async def create_category(category: CategoryCreate, db: Session = Depends(get_db)):
    """Create a new category."""
    new_category = Category(**category.model_dump())
    db.add(new_category)
    db.commit()
    db.refresh(new_category)
    return new_category

@router.get("/", response_model=List[CategoryResponse])
async def list_categories(
    business_id: Optional[str] = None,
    type: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """List all categories."""
    query = db.query(Category).filter(Category.is_active == True)

    if business_id:
        query = query.filter(
            (Category.business_id == business_id) | (Category.business_id == None)
        )
    if type:
        query = query.filter(Category.type == type)

    return query.all()

@router.get("/{category_id}", response_model=CategoryResponse)
async def get_category(category_id: str, db: Session = Depends(get_db)):
    """Get a specific category."""
    category = db.query(Category).filter(Category.id == category_id).first()
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    return category
