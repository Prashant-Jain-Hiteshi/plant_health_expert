from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from app.models.base import BaseModel

class Division(BaseModel):
    __tablename__ = "divisions"
    
    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    tenant_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    kingdomId = Column(Integer, ForeignKey("kingdoms.id", ondelete="CASCADE"), nullable=False)
    name = Column(String, nullable=False)
    commonName = Column(String, nullable=True)
    description = Column(Text, nullable=True)
    createdAt = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updatedAt = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Relationships
    kingdom = relationship("Kingdom", back_populates="divisions")
    classes = relationship("Class", back_populates="division", cascade="all, delete-orphan")
    
    # Indexes and constraints
    __table_args__ = (
        Index('ix_divisions_tenant_kingdom_name', 'tenant_id', 'kingdomId', 'name', unique=True),
        Index('ix_divisions_kingdom_id', 'kingdomId'),
        Index('ix_divisions_tenant_id', 'tenant_id'),
    )
    
