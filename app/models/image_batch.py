from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Index
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.models.base import TenantBaseModel

class ImageBatch(TenantBaseModel):
    __tablename__ = "image_batches"
    
    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    imageGroupId = Column(Integer, ForeignKey("image_groups.id", ondelete="CASCADE"), nullable=False)
    batchName = Column(String, nullable=False)
    uploadDate = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    uploadedBy = Column(String, nullable=True)
    processStatus = Column(String, default="pending", nullable=False)
    notes = Column(String, nullable=True)
    createdAt = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updatedAt = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Relationships
    image_group = relationship("ImageGroup", back_populates="image_batches")
    images = relationship("Image", back_populates="image_batch", cascade="all, delete-orphan")

# Create index for imageGroupId
__table_args__ = (
    Index('ix_image_batches_image_group_id', 'imageGroupId'),
)
