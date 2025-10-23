from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, func, Index
from sqlalchemy.orm import relationship
from app.database import Base


class PlantTreatment(Base):
    __tablename__ = "plant_treatments"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # Foreign keys
    individualPlantId = Column("individual_plant_id", Integer, ForeignKey("individual_plants.id", ondelete="CASCADE"), nullable=False, index=True)
    plantDiagnosisId = Column("plant_diagnosis_id", Integer, ForeignKey("plant_diagnoses.id", ondelete="SET NULL"), nullable=True, index=True)
    treatmentId = Column("treatment_id", Integer, ForeignKey("treatments.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Treatment application details
    startDate = Column("start_date", DateTime(timezone=True), server_default=func.now(), nullable=False)
    endDate = Column("end_date", DateTime(timezone=True), nullable=True)
    dosageApplied = Column("dosage_applied", String(200), nullable=True)
    frequency = Column(String(100), nullable=True)
    administeredBy = Column("administered_by", String(200), nullable=True)
    effectiveness = Column(String(50), nullable=True)  # e.g., "High", "Medium", "Low"
    notes = Column(String(2000), nullable=True)
    
    # Timestamps
    createdAt = Column("created_at", DateTime(timezone=True), server_default=func.now(), nullable=False)
    updatedAt = Column("updated_at", DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Multi-tenancy support
    tenant_id = Column(String(36), nullable=False, index=True)
    
    # Relationships
    plant = relationship("IndividualPlant", back_populates="plantTreatments")
    plantDiagnosis = relationship("PlantDiagnosis", back_populates="plantTreatments")
    treatment = relationship("Treatment", back_populates="plantTreatments")
    
    # Indexes for performance
    __table_args__ = (
        Index('idx_plant_treatments_plant', 'individual_plant_id'),
        Index('idx_plant_treatments_diagnosis', 'plant_diagnosis_id'),
        Index('idx_plant_treatments_treatment', 'treatment_id'),
        Index('idx_plant_treatments_start_date', 'start_date'),
        Index('idx_plant_treatments_tenant', 'tenant_id'),
    )
    
    def __repr__(self):
        return f"<PlantTreatment(id={self.id}, plantId={self.individualPlantId}, treatmentId={self.treatmentId})>"
