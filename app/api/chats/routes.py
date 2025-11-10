from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import and_
from app.core.database import get_db
from app.models.chat import Chat
from app.models.property import Property
from app.models.user import User
from app.api.dependencies import get_current_user
from app.api.chats.schemas import ChatInitiate, ChatResponse
import uuid

router = APIRouter(prefix="/chats", tags=["chats"])


@router.get("", response_model=list[ChatResponse])
def get_chats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all chat sessions for the logged-in user."""
    chats = db.query(Chat).filter(
        or_(Chat.owner_id == current_user.id, Chat.tenant_id == current_user.id)
    ).all()
    return chats


@router.post("/initiate", response_model=ChatResponse, status_code=status.HTTP_201_CREATED)
def initiate_chat(
    chat_data: ChatInitiate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Initiate a chat session (returns chatRoomId)."""
    # Verify property exists
    property = db.query(Property).filter(Property.id == chat_data.property_id).first()
    if not property:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Property not found"
        )
    
    # Check if chat already exists
    existing_chat = db.query(Chat).filter(
        and_(
            Chat.property_id == chat_data.property_id,
            Chat.tenant_id == current_user.id,
            Chat.owner_id == property.owner_id
        )
    ).first()
    
    if existing_chat:
        return existing_chat
    
    # Create new chat
    chat_room_id = str(uuid.uuid4())
    new_chat = Chat(
        chat_room_id=chat_room_id,
        property_id=chat_data.property_id,
        owner_id=property.owner_id,
        tenant_id=current_user.id
    )
    
    db.add(new_chat)
    db.commit()
    db.refresh(new_chat)
    
    return new_chat

