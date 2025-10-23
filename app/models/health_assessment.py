from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, func, Index
from sqlalchemy.orm import relationship
from app.database import Base


class HealthAssessment(Base):
    __tablename__ = "health_assessments"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # Foreign keys
    individualPlantId = Column("individual_plant_id", Integer, ForeignKey("individual_plants.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Assessment data
    assessmentDate = Column("assessment_date", DateTime(timezone=True), server_default=func.now(), nullable=False)
    overallHealth = Column("overall_health", String(100), nullable=True)
    growthRate = Column("growth_rate", String(100), nullable=True)
    colorQuality = Column("color_quality", String(100), nullable=True)
    structuralIntegrity = Column("structural_integrity", String(100), nullable=True)
    notes = Column(String(2000), nullable=True)
    assessedBy = Column("assessed_by", String(200), nullable=True)
    
    # Timestamps
    createdAt = Column("created_at", DateTime(timezone=True), server_default=func.now(), nullable=False)
    updatedAt = Column("updated_at", DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Multi-tenancy support
    tenant_id = Column(String(36), nullable=False, index=True)
    
    # Relationships
    plant = relationship("IndividualPlant", back_populates="healthAssessments")
    observedSymptoms = relationship("ObservedSymptom", back_populates="healthAssessment", cascade="all, delete-orphan")
    plantDiagnoses = relationship("PlantDiagnosis", back_populates="healthAssessment", cascade="all, delete-orphan")
    
    # Placeholder relationships for future implementation
    # images = relationship("Image", back_populates="healthAssessment", cascade="all, delete-orphan")
    
    # Indexes for performance
    __table_args__ = (
        Index('idx_health_assessments_plant', 'individual_plant_id'),
        Index('idx_health_assessments_date', 'assessment_date'),
        Index('idx_health_assessments_tenant', 'tenant_id'),
        Index('idx_health_assessments_plant_date', 'individual_plant_id', 'assessment_date'),
    )
    
    def __repr__(self):
        return f"<HealthAssessment(id={self.id}, plantId={self.individualPlantId}, overallHealth='{self.overallHealth}')>"
