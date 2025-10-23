from sqlalchemy import Column, Integer, String, DateTime, func, Index
from sqlalchemy.orm import relationship
from app.database import Base


class Disease(Base):
    __tablename__ = "diseases"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # Core fields
    diseaseName = Column("disease_name", String(200), nullable=False, unique=True)
    diseaseType = Column("disease_type", String(100), nullable=True)
    pathogenType = Column("pathogen_type", String(100), nullable=True)
    description = Column(String(2000), nullable=True)
    transmissionMode = Column("transmission_mode", String(500), nullable=True)
    severity = Column(String(50), nullable=True)
    treatment = Column(String(2000), nullable=True)
    
    # Timestamps
    createdAt = Column("created_at", DateTime(timezone=True), server_default=func.now(), nullable=False)
    updatedAt = Column("updated_at", DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Multi-tenancy support
    tenant_id = Column(String(36), nullable=False, index=True)
    
    # Relationships
    symptoms = relationship("DiseaseSymptomRelationship", back_populates="disease", cascade="all, delete-orphan")
    susceptibilities = relationship("PlantDiseaseSusceptibility", back_populates="disease", cascade="all, delete-orphan")
    plantDiagnoses = relationship("PlantDiagnosis", back_populates="disease", cascade="all, delete-orphan")
    
    # Research relationships
    researchFindings = relationship("ResearchFinding", back_populates="disease", cascade="all, delete-orphan")
    
    # Placeholder relationships for future implementation
    # images = relationship("Image", back_populates="disease", cascade="all, delete-orphan")
    
    # Indexes for performance
    __table_args__ = (
        Index('idx_diseases_tenant_name', 'tenant_id', 'disease_name'),
        Index('idx_diseases_type', 'disease_type'),
        Index('idx_diseases_pathogen', 'pathogen_type'),
        Index('idx_diseases_severity', 'severity'),
    )
    
    def __repr__(self):
        return f"<Disease(id={self.id}, diseaseName='{self.diseaseName}', diseaseType='{self.diseaseType}')>"
