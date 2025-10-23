from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Numeric, Index
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base
from uuid import UUID
import uuid


class PlantSpecies(Base):
    __tablename__ = "plant_species"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    genusId = Column(Integer, ForeignKey("genera.id", ondelete="SET NULL"), nullable=True, index=True)
    scientificName = Column(String(255), unique=True, nullable=False, index=True)
    commonName = Column(String(255), nullable=True)
    species = Column(String(255), nullable=True)
    description = Column(Text, nullable=True)
    nativeRegion = Column(String(255), nullable=True)
    growthHabit = Column(String(255), nullable=True)
    matureHeight = Column(Numeric(8, 2), nullable=True)
    matureWidth = Column(Numeric(8, 2), nullable=True)
    lifeCycleType = Column(String(255), nullable=True)
    lightRequirements = Column(String(255), nullable=True)
    waterRequirements = Column(String(255), nullable=True)
    soilType = Column(String(255), nullable=True)
    hardiness = Column(String(255), nullable=True)
    createdAt = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updatedAt = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Multi-tenancy support
    tenant_id = Column(String(36), nullable=False, index=True)

    # Relationships
    genus = relationship("Genus", back_populates="plant_species")
    individual_plants = relationship("IndividualPlant", back_populates="species", cascade="all, delete-orphan")
    
    # Environmental relationships
    environmentalRequirements = relationship("PlantEnvironmentalRequirement", back_populates="species", cascade="all, delete-orphan")
    
    # Disease relationships
    diseaseSusceptibilities = relationship("PlantDiseaseSusceptibility", back_populates="species", cascade="all, delete-orphan")
    
    # Research relationships
    studyParticipants = relationship("StudyParticipant", back_populates="plantSpecies", cascade="all, delete-orphan")
    researchFindings = relationship("ResearchFinding", back_populates="plantSpecies", cascade="all, delete-orphan")
    
    # Placeholder relationships for future implementation
    # images = relationship("Image", back_populates="plant_species")

    # Indexes for performance
    __table_args__ = (
        Index('idx_plant_species_genus_tenant', 'genusId', 'tenant_id'),
        Index('idx_plant_species_scientific_name', 'scientificName'),
        Index('idx_plant_species_tenant', 'tenant_id'),
    )

    def __repr__(self):
        return f"<PlantSpecies(id={self.id}, scientificName='{self.scientificName}', commonName='{self.commonName}')>"
