from sqlalchemy import Column, Integer, String, Text, DateTime, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from app.models.base import BaseModel

class Kingdom(BaseModel):
    __tablename__ = "kingdoms"
    
    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    tenant_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    name = Column(String, nullable=False)
    commonName = Column(String, nullable=True)
    description = Column(Text, nullable=True)
    createdAt = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updatedAt = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Relationships
    divisions = relationship("Division", back_populates="kingdom", cascade="all, delete-orphan")
    
    # Indexes and constraints
    __table_args__ = (
        Index('ix_kingdoms_tenant_name', 'tenant_id', 'name', unique=True),
        Index('ix_kingdoms_tenant_id', 'tenant_id'),
    )
    
