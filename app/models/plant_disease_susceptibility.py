from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, func, Index, UniqueConstraint
from sqlalchemy.orm import relationship
from app.database import Base


class PlantDiseaseSusceptibility(Base):
    __tablename__ = "plant_disease_susceptibility"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # Foreign keys
    plantSpeciesId = Column("plant_species_id", Integer, ForeignKey("plant_species.id", ondelete="CASCADE"), nullable=False, index=True)
    diseaseId = Column("disease_id", Integer, ForeignKey("diseases.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Susceptibility details
    susceptibilityLevel = Column("susceptibility_level", String(50), nullable=True)
    conditions = Column(String(1000), nullable=True)
    notes = Column(String(2000), nullable=True)
    
    # Timestamps
    createdAt = Column("created_at", DateTime(timezone=True), server_default=func.now(), nullable=False)
    updatedAt = Column("updated_at", DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Multi-tenancy support
    tenant_id = Column(String(36), nullable=False, index=True)
    
    # Relationships
    species = relationship("PlantSpecies", back_populates="diseaseSusceptibilities")
    disease = relationship("Disease", back_populates="susceptibilities")
    
    # Constraints and indexes
    __table_args__ = (
        UniqueConstraint('plant_species_id', 'disease_id', 'tenant_id', name='uq_species_disease_tenant'),
        Index('idx_plant_disease_susc_species', 'plant_species_id'),
        Index('idx_plant_disease_susc_disease', 'disease_id'),
        Index('idx_plant_disease_susc_tenant', 'tenant_id'),
    )
    
    def __repr__(self):
        return f"<PlantDiseaseSusceptibility(id={self.id}, plantSpeciesId={self.plantSpeciesId}, diseaseId={self.diseaseId})>"
