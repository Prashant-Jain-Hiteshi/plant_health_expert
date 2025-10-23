from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from app.models.base import BaseModel

class Family(BaseModel):
    __tablename__ = "families"
    
    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    tenant_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    orderId = Column(Integer, ForeignKey("orders.id", ondelete="CASCADE"), nullable=False)
    name = Column(String, nullable=False)
    commonName = Column(String, nullable=True)
    description = Column(Text, nullable=True)
    createdAt = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updatedAt = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Relationships
    order = relationship("Order", back_populates="families")
    genera = relationship("Genus", back_populates="family", cascade="all, delete-orphan")
    
    # Indexes and constraints
    __table_args__ = (
        Index('ix_families_tenant_order_name', 'tenant_id', 'orderId', 'name', unique=True),
        Index('ix_families_order_id', 'orderId'),
        Index('ix_families_tenant_id', 'tenant_id'),
    )
    
