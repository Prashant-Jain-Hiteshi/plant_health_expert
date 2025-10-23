from sqlalchemy import Column, Integer, String, DateTime, func, Index
from sqlalchemy.orm import relationship
from app.database import Base


class EnvironmentalFactor(Base):
    __tablename__ = "environmental_factors"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # Core fields
    factorName = Column("factor_name", String(100), nullable=False, unique=True)
    description = Column(String(500), nullable=True)
    unit = Column(String(20), nullable=True)
    category = Column(String(50), nullable=True)
    
    # Timestamps
    createdAt = Column("created_at", DateTime(timezone=True), server_default=func.now(), nullable=False)
    updatedAt = Column("updated_at", DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Multi-tenancy support
    tenant_id = Column(String(36), nullable=False, index=True)
    
    # Relationships
    requirements = relationship("PlantEnvironmentalRequirement", back_populates="environmentalFactor", cascade="all, delete-orphan")
    measurements = relationship("EnvironmentalMeasurement", back_populates="environmentalFactor", cascade="all, delete-orphan")
    
    # Alert relationships
    alertThresholds = relationship("AlertThreshold", back_populates="environmentalFactor", cascade="all, delete-orphan")
    
    # Indexes for performance
    __table_args__ = (
        Index('idx_environmental_factors_tenant_factor', 'tenant_id', 'factor_name'),
        Index('idx_environmental_factors_category', 'category'),
    )
    
    def __repr__(self):
        return f"<EnvironmentalFactor(id={self.id}, factorName='{self.factorName}', unit='{self.unit}')>"
