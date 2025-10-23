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
    division_id = Column(Integer, ForeignKey("divisions.id", ondelete="CASCADE"), name="divisionId", nullable=False)
    name = Column(String, nullable=False)
    common_name = Column(String, name="commonName", nullable=True)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), name="createdAt", server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), name="updatedAt", server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Relationships
    division = relationship("Division", back_populates="classes")
    orders = relationship("Order", back_populates="class_", cascade="all, delete-orphan")
    
    # Indexes and constraints
    __table_args__ = (
        Index('ix_classes_tenant_division_name', 'tenant_id', 'division_id', 'name', unique=True),
        Index('ix_classes_division_id', 'division_id'),
        Index('ix_classes_tenant_id', 'tenant_id'),
    )
    
    @property
    def divisionId(self):
        return self.division_id
    
    @property
    def commonName(self):
        return self.common_name
    
    @property
    def createdAt(self):
        return self.created_at
    
    @property
    def updatedAt(self):
        return self.updated_at
