from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, func, Index
from sqlalchemy.orm import relationship
from app.database import Base


class StudyParticipant(Base):
    __tablename__ = "study_participants"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # Foreign keys
    researchStudyId = Column("research_study_id", Integer, ForeignKey("research_studies.id", ondelete="CASCADE"), nullable=False, index=True)
    plantSpeciesId = Column("plant_species_id", Integer, ForeignKey("plant_species.id", ondelete="SET NULL"), nullable=True, index=True)
    individualPlantId = Column("individual_plant_id", Integer, ForeignKey("individual_plants.id", ondelete="SET NULL"), nullable=True, index=True)
    
    # Participant details
    participantRole = Column("participant_role", String(100), nullable=True)
    enrollmentDate = Column("enrollment_date", DateTime(timezone=True), server_default=func.now(), nullable=False)
    notes = Column(String(2000), nullable=True)
    
    # Timestamps
    createdAt = Column("created_at", DateTime(timezone=True), server_default=func.now(), nullable=False)
    updatedAt = Column("updated_at", DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Multi-tenancy support
    tenant_id = Column(String(36), nullable=False, index=True)
    
    # Relationships
    researchStudy = relationship("ResearchStudy", back_populates="participants")
    plantSpecies = relationship("PlantSpecies", back_populates="studyParticipants")
    individualPlant = relationship("IndividualPlant", back_populates="studyParticipants")
    
    # Indexes for performance
    __table_args__ = (
        Index('idx_study_participants_study', 'research_study_id'),
        Index('idx_study_participants_species', 'plant_species_id'),
        Index('idx_study_participants_plant', 'individual_plant_id'),
        Index('idx_study_participants_tenant', 'tenant_id'),
        Index('idx_study_participants_enrollment', 'enrollment_date'),
    )
    
    def __repr__(self):
        return f"<StudyParticipant(id={self.id}, studyId={self.researchStudyId}, role='{self.participantRole}')>"
