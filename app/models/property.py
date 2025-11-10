from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, ARRAY
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class Property(Base):
    __tablename__ = "properties"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(String, nullable=False)
    type = Column(String, nullable=False)  # "Rent" or "Sale"
    price = Column(Float, nullable=False)
    city = Column(String, nullable=False)
    locality = Column(String, nullable=False)
    address = Column(String, nullable=False)
    amenities = Column(ARRAY(String), default=[])
    images = Column(ARRAY(String), default=[])
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    owner = relationship("User", back_populates="properties")
    chats = relationship("Chat", back_populates="property", cascade="all, delete-orphan")

