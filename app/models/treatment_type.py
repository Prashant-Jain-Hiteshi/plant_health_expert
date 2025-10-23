from sqlalchemy import Column, Integer, String, DateTime, func, Index
from sqlalchemy.orm import relationship
from app.database import Base


class TreatmentType(Base):
    __tablename__ = "treatment_types"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # Core fields
    typeName = Column("type_name", String(100), nullable=False, unique=True)
    category = Column(String(100), nullable=True)
    description = Column(String(2000), nullable=True)
    
    # Timestamps
    createdAt = Column("created_at", DateTime(timezone=True), server_default=func.now(), nullable=False)
    updatedAt = Column("updated_at", DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Multi-tenancy support
    tenant_id = Column(String(36), nullable=False, index=True)
    
    # Relationships
    treatments = relationship("Treatment", back_populates="treatmentType", cascade="all, delete-orphan")
    
    # Indexes for performance
    __table_args__ = (
        Index('idx_treatment_types_tenant_name', 'tenant_id', 'type_name'),
        Index('idx_treatment_types_category', 'category'),
    )
    
    def __repr__(self):
        return f"<TreatmentType(id={self.id}, typeName='{self.typeName}', category='{self.category}')>"
