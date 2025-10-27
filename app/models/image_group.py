from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.models.base import TenantBaseModel

class ImageGroup(TenantBaseModel):
    __tablename__ = "image_groups"
    
    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    groupName = Column(String, nullable=False)
    description = Column(String, nullable=True)
    createdAt = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updatedAt = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Relationships
    image_batches = relationship("ImageBatch", back_populates="image_group", cascade="all, delete-orphan")
