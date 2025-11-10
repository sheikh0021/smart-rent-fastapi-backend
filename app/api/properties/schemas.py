from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime


class PropertyCreate(BaseModel):
    title: str
    description: str
    type: str  # "Rent" or "Sale"
    price: float
    city: str
    locality: str
    address: str
    amenities: List[str] = []
    images: List[str] = []


class PropertyUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    type: Optional[str] = None
    price: Optional[float] = None
    city: Optional[str] = None
    locality: Optional[str] = None
    address: Optional[str] = None
    amenities: Optional[List[str]] = None
    images: Optional[List[str]] = None


class PropertyResponse(BaseModel):
    id: int
    title: str
    description: str
    type: str
    price: float
    city: str
    locality: str
    address: str
    amenities: List[str]
    images: List[str]
    owner_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class PropertyListResponse(BaseModel):
    items: List[PropertyResponse]
    total: int
    page: int
    page_size: int

