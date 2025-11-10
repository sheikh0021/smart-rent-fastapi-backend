from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    role = Column(String, nullable=False)  # "tenant" or "owner"
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    properties = relationship("Property", back_populates="owner", cascade="all, delete-orphan")
    owned_chats = relationship("Chat", foreign_keys="Chat.owner_id", back_populates="owner")
    tenant_chats = relationship("Chat", foreign_keys="Chat.tenant_id", back_populates="tenant")

