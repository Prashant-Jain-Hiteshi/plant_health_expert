from sqlalchemy import Column, Integer, String, DateTime, func, Index
from sqlalchemy.orm import relationship
from app.database import Base


class DiseaseSymptom(Base):
    __tablename__ = "disease_symptoms"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # Core fields
    symptomName = Column("symptom_name", String(200), nullable=False, unique=True)
    description = Column(String(2000), nullable=True)
    affectedPart = Column("affected_part", String(100), nullable=True)
    visualIndicators = Column("visual_indicators", String(1000), nullable=True)
    
    # Timestamps
    createdAt = Column("created_at", DateTime(timezone=True), server_default=func.now(), nullable=False)
    updatedAt = Column("updated_at", DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Multi-tenancy support
    tenant_id = Column(String(36), nullable=False, index=True)
    
    # Relationships
    diseaseRelationships = relationship("DiseaseSymptomRelationship", back_populates="symptom", cascade="all, delete-orphan")
    observedSymptoms = relationship("ObservedSymptom", back_populates="symptom", cascade="all, delete-orphan")
    
    # Placeholder relationships for future implementation
    
    # Indexes for performance
    __table_args__ = (
        Index('idx_disease_symptoms_tenant_name', 'tenant_id', 'symptom_name'),
        Index('idx_disease_symptoms_affected_part', 'affected_part'),
    )
    
    def __repr__(self):
        return f"<DiseaseSymptom(id={self.id}, symptomName='{self.symptomName}', affectedPart='{self.affectedPart}')>"
