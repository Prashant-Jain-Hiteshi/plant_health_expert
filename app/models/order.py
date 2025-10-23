from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from app.models.base import BaseModel

class Order(BaseModel):
    __tablename__ = "orders"
    
    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    tenant_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    classId = Column(Integer, ForeignKey("classes.id", ondelete="CASCADE"), nullable=False)
    name = Column(String, nullable=False)
    commonName = Column(String, nullable=True)
    description = Column(Text, nullable=True)
    createdAt = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updatedAt = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Relationships
    class_ = relationship("Class", back_populates="orders")
    families = relationship("Family", back_populates="order", cascade="all, delete-orphan")
    
    # Indexes and constraints
    __table_args__ = (
        Index('ix_orders_tenant_class_name', 'tenant_id', 'classId', 'name', unique=True),
        Index('ix_orders_class_id', 'classId'),
        Index('ix_orders_tenant_id', 'tenant_id'),
    )
    
