from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, func, Index
from sqlalchemy.orm import relationship
from app.database import Base


class ResearchFinding(Base):
    __tablename__ = "research_findings"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # Foreign keys
    researchStudyId = Column("research_study_id", Integer, ForeignKey("research_studies.id", ondelete="CASCADE"), nullable=False, index=True)
    plantSpeciesId = Column("plant_species_id", Integer, ForeignKey("plant_species.id", ondelete="SET NULL"), nullable=True, index=True)
    diseaseId = Column("disease_id", Integer, ForeignKey("diseases.id", ondelete="SET NULL"), nullable=True, index=True)
    
    # Finding details
    findingType = Column("finding_type", String(100), nullable=True)
    findingDate = Column("finding_date", DateTime(timezone=True), server_default=func.now(), nullable=False)
    summary = Column(String(2000), nullable=True)
    details = Column(String(5000), nullable=True)
    
    # Timestamps
    createdAt = Column("created_at", DateTime(timezone=True), server_default=func.now(), nullable=False)
    updatedAt = Column("updated_at", DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Multi-tenancy support
    tenant_id = Column(String(36), nullable=False, index=True)
    
    # Relationships
    researchStudy = relationship("ResearchStudy", back_populates="findings")
    plantSpecies = relationship("PlantSpecies", back_populates="researchFindings")
    disease = relationship("Disease", back_populates="researchFindings")
    
    # Indexes for performance
    __table_args__ = (
        Index('idx_research_findings_study', 'research_study_id'),
        Index('idx_research_findings_species', 'plant_species_id'),
        Index('idx_research_findings_disease', 'disease_id'),
        Index('idx_research_findings_tenant', 'tenant_id'),
        Index('idx_research_findings_date', 'finding_date'),
        Index('idx_research_findings_type', 'finding_type'),
    )
    
    def __repr__(self):
        return f"<ResearchFinding(id={self.id}, studyId={self.researchStudyId}, findingType='{self.findingType}')>"
