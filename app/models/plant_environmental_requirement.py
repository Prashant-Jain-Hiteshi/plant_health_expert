from sqlalchemy import Column, Integer, String, DateTime, Numeric, ForeignKey, func, Index, UniqueConstraint
from sqlalchemy.orm import relationship
from app.database import Base


class PlantEnvironmentalRequirement(Base):
    __tablename__ = "plant_environmental_requirements"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # Foreign keys
    plantSpeciesId = Column("plant_species_id", Integer, ForeignKey("plant_species.id", ondelete="CASCADE"), nullable=False, index=True)
    environmentalFactorId = Column("environmental_factor_id", Integer, ForeignKey("environmental_factors.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Requirement values (using Decimal(10, 2) as in Prisma schema)
    minValue = Column("min_value", Numeric(10, 2), nullable=True)
    maxValue = Column("max_value", Numeric(10, 2), nullable=True)
    optimalValue = Column("optimal_value", Numeric(10, 2), nullable=True)
    notes = Column(String(1000), nullable=True)
    
    # Timestamps
    createdAt = Column("created_at", DateTime(timezone=True), server_default=func.now(), nullable=False)
    updatedAt = Column("updated_at", DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Multi-tenancy support
    tenant_id = Column(String(36), nullable=False, index=True)
    
    # Relationships
    species = relationship("PlantSpecies", back_populates="environmentalRequirements")
    environmentalFactor = relationship("EnvironmentalFactor", back_populates="requirements")
    
    # Constraints and indexes
    __table_args__ = (
        UniqueConstraint('plant_species_id', 'environmental_factor_id', 'tenant_id', name='uq_species_factor_tenant'),
        Index('idx_plant_env_req_species', 'plant_species_id'),
        Index('idx_plant_env_req_factor', 'environmental_factor_id'),
        Index('idx_plant_env_req_tenant', 'tenant_id'),
    )
    
    def __repr__(self):
        return f"<PlantEnvironmentalRequirement(id={self.id}, plantSpeciesId={self.plantSpeciesId}, factorId={self.environmentalFactorId})>"
