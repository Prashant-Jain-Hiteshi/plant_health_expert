from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, func, Index
from sqlalchemy.orm import relationship
from app.database import Base


class PlantDiagnosis(Base):
    __tablename__ = "plant_diagnoses"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # Foreign keys
    individualPlantId = Column("individual_plant_id", Integer, ForeignKey("individual_plants.id", ondelete="CASCADE"), nullable=False, index=True)
    healthAssessmentId = Column("health_assessment_id", Integer, ForeignKey("health_assessments.id", ondelete="SET NULL"), nullable=True, index=True)
    diseaseId = Column("disease_id", Integer, ForeignKey("diseases.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Diagnosis details
    diagnosisDate = Column("diagnosis_date", DateTime(timezone=True), server_default=func.now(), nullable=False)
    confidence = Column(String(50), nullable=True)  # e.g., "High", "Medium", "Low"
    diagnosedBy = Column("diagnosed_by", String(200), nullable=True)
    notes = Column(String(2000), nullable=True)
    
    # Timestamps
    createdAt = Column("created_at", DateTime(timezone=True), server_default=func.now(), nullable=False)
    updatedAt = Column("updated_at", DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Multi-tenancy support
    tenant_id = Column(String(36), nullable=False, index=True)
    
    # Relationships
    plant = relationship("IndividualPlant", back_populates="plantDiagnoses")
    healthAssessment = relationship("HealthAssessment", back_populates="plantDiagnoses")
    disease = relationship("Disease", back_populates="plantDiagnoses")
    plantTreatments = relationship("PlantTreatment", back_populates="plantDiagnosis", cascade="all, delete-orphan")
    
    # Placeholder relationships for future implementation
    
    # Indexes for performance
    __table_args__ = (
        Index('idx_plant_diagnoses_plant', 'individual_plant_id'),
        Index('idx_plant_diagnoses_assessment', 'health_assessment_id'),
        Index('idx_plant_diagnoses_disease', 'disease_id'),
        Index('idx_plant_diagnoses_date', 'diagnosis_date'),
        Index('idx_plant_diagnoses_tenant', 'tenant_id'),
    )
    
    def __repr__(self):
        return f"<PlantDiagnosis(id={self.id}, plantId={self.individualPlantId}, diseaseId={self.diseaseId})>"
