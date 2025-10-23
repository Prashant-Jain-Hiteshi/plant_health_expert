from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, func, Index, UniqueConstraint
from sqlalchemy.orm import relationship
from app.database import Base


class DiseaseSymptomRelationship(Base):
    __tablename__ = "disease_symptom_relationships"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # Foreign keys
    diseaseId = Column("disease_id", Integer, ForeignKey("diseases.id", ondelete="CASCADE"), nullable=False, index=True)
    symptomId = Column("symptom_id", Integer, ForeignKey("disease_symptoms.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Relationship details
    typicalSeverity = Column("typical_severity", String(50), nullable=True)
    progressionStage = Column("progression_stage", String(100), nullable=True)
    
    # Timestamps
    createdAt = Column("created_at", DateTime(timezone=True), server_default=func.now(), nullable=False)
    updatedAt = Column("updated_at", DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Multi-tenancy support
    tenant_id = Column(String(36), nullable=False, index=True)
    
    # Relationships
    disease = relationship("Disease", back_populates="symptoms")
    symptom = relationship("DiseaseSymptom", back_populates="diseaseRelationships")
    
    # Constraints and indexes
    __table_args__ = (
        UniqueConstraint('disease_id', 'symptom_id', 'tenant_id', name='uq_disease_symptom_tenant'),
        Index('idx_disease_symptom_rel_disease', 'disease_id'),
        Index('idx_disease_symptom_rel_symptom', 'symptom_id'),
        Index('idx_disease_symptom_rel_tenant', 'tenant_id'),
    )
    
    def __repr__(self):
        return f"<DiseaseSymptomRelationship(id={self.id}, diseaseId={self.diseaseId}, symptomId={self.symptomId})>"
