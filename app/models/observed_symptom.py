from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, func, Index
from sqlalchemy.orm import relationship
from app.database import Base


class ObservedSymptom(Base):
    __tablename__ = "observed_symptoms"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # Foreign keys
    healthAssessmentId = Column("health_assessment_id", Integer, ForeignKey("health_assessments.id", ondelete="CASCADE"), nullable=False, index=True)
    symptomId = Column("symptom_id", Integer, ForeignKey("disease_symptoms.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Observation details
    severity = Column(String(50), nullable=True)
    location = Column(String(200), nullable=True)  # Location on plant (e.g., "Upper leaves", "Stem")
    notes = Column(String(2000), nullable=True)
    
    # Timestamps
    createdAt = Column("created_at", DateTime(timezone=True), server_default=func.now(), nullable=False)
    updatedAt = Column("updated_at", DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Multi-tenancy support
    tenant_id = Column(String(36), nullable=False, index=True)
    
    # Relationships
    healthAssessment = relationship("HealthAssessment", back_populates="observedSymptoms")
    symptom = relationship("DiseaseSymptom", back_populates="observedSymptoms")
    
    # Indexes for performance
    __table_args__ = (
        Index('idx_observed_symptoms_assessment', 'health_assessment_id'),
        Index('idx_observed_symptoms_symptom', 'symptom_id'),
        Index('idx_observed_symptoms_tenant', 'tenant_id'),
    )
    
    def __repr__(self):
        return f"<ObservedSymptom(id={self.id}, assessmentId={self.healthAssessmentId}, symptomId={self.symptomId})>"
