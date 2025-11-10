from pydantic import BaseModel
from datetime import datetime


class ChatInitiate(BaseModel):
    property_id: int


class ChatResponse(BaseModel):
    id: int
    chat_room_id: str
    property_id: int
    owner_id: int
    tenant_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

