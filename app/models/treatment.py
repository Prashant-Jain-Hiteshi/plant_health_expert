from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, func, Index
from sqlalchemy.orm import relationship
from app.database import Base


class Treatment(Base):
    __tablename__ = "treatments"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # Foreign keys
    treatmentTypeId = Column("treatment_type_id", Integer, ForeignKey("treatment_types.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Core fields
    treatmentName = Column("treatment_name", String(200), nullable=False)
    description = Column(String(2000), nullable=True)
    activeIngredient = Column("active_ingredient", String(500), nullable=True)
    dosage = Column(String(200), nullable=True)
    applicationMethod = Column("application_method", String(200), nullable=True)
    frequency = Column(String(100), nullable=True)
    precautions = Column(String(2000), nullable=True)
    
    # Timestamps
    createdAt = Column("created_at", DateTime(timezone=True), server_default=func.now(), nullable=False)
    updatedAt = Column("updated_at", DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Multi-tenancy support
    tenant_id = Column(String(36), nullable=False, index=True)
    
    # Relationships
    treatmentType = relationship("TreatmentType", back_populates="treatments")
    plantTreatments = relationship("PlantTreatment", back_populates="treatment", cascade="all, delete-orphan")
    
    # Indexes for performance
    __table_args__ = (
        Index('idx_treatments_type', 'treatment_type_id'),
        Index('idx_treatments_tenant_name', 'tenant_id', 'treatment_name'),
        Index('idx_treatments_tenant', 'tenant_id'),
    )
    
    def __repr__(self):
        return f"<Treatment(id={self.id}, treatmentName='{self.treatmentName}', typeId={self.treatmentTypeId})>"
