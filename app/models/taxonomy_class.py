from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from app.models.base import BaseModel

class Class(BaseModel):
    __tablename__ = "classes"
    
    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    tenant_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    divisionId = Column(Integer, ForeignKey("divisions.id", ondelete="CASCADE"), nullable=False)
    name = Column(String, nullable=False)
    commonName = Column(String, nullable=True)
    description = Column(Text, nullable=True)
    createdAt = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updatedAt = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Relationships
    division = relationship("Division", back_populates="classes")
    orders = relationship("Order", back_populates="class_", cascade="all, delete-orphan")
    
    # Indexes and constraints
    __table_args__ = (
        Index('ix_classes_tenant_division_name', 'tenant_id', 'divisionId', 'name', unique=True),
        Index('ix_classes_division_id', 'divisionId'),
        Index('ix_classes_tenant_id', 'tenant_id'),
    )
    
