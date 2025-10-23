from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Enum, Index
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base
import enum


class HealthStatus(enum.Enum):
    HEALTHY = "HEALTHY"
    STRESSED = "STRESSED"
    DISEASED = "DISEASED"
    CRITICAL = "CRITICAL"
    DEAD = "DEAD"
    RECOVERING = "RECOVERING"


class IndividualPlant(Base):
    __tablename__ = "individual_plants"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    plantSpeciesId = Column(Integer, ForeignKey("plant_species.id", ondelete="CASCADE"), nullable=False, index=True)
    locationId = Column(Integer, ForeignKey("locations.id", ondelete="SET NULL"), nullable=True, index=True)
    plantTag = Column(String(255), unique=True, nullable=False, index=True)
    plantName = Column(String(255), nullable=True)
    plantingDate = Column(DateTime(timezone=True), nullable=True)
    acquisitionSource = Column(String(255), nullable=True)
    healthStatus = Column(Enum(HealthStatus), nullable=False, default=HealthStatus.HEALTHY, index=True)
    notes = Column(Text, nullable=True)
    createdAt = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updatedAt = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Multi-tenancy support
    tenant_id = Column(String(36), nullable=False, index=True)

    # Relationships
    species = relationship("PlantSpecies", back_populates="individual_plants")
    location = relationship("Location", back_populates="individual_plants")
    
    # Health relationships
    healthAssessments = relationship("HealthAssessment", back_populates="plant", cascade="all, delete-orphan")
    plantDiagnoses = relationship("PlantDiagnosis", back_populates="plant", cascade="all, delete-orphan")
    plantTreatments = relationship("PlantTreatment", back_populates="plant", cascade="all, delete-orphan")
    
    # Research relationships
    studyParticipants = relationship("StudyParticipant", back_populates="individualPlant", cascade="all, delete-orphan")
    
    # Placeholder relationships for future implementation
    # images = relationship("Image", back_populates="individual_plant")

    # Indexes for performance
    __table_args__ = (
        Index('idx_individual_plants_species_tenant', 'plantSpeciesId', 'tenant_id'),
        Index('idx_individual_plants_location_tenant', 'locationId', 'tenant_id'),
        Index('idx_individual_plants_health_status', 'healthStatus'),
        Index('idx_individual_plants_plant_tag', 'plantTag'),
        Index('idx_individual_plants_tenant', 'tenant_id'),
    )

    def __repr__(self):
        return f"<IndividualPlant(id={self.id}, plantTag='{self.plantTag}', plantName='{self.plantName}', healthStatus='{self.healthStatus.value}')>"
