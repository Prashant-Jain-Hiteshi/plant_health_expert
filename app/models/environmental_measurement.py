from sqlalchemy import Column, Integer, String, DateTime, Numeric, ForeignKey, func, Index
from sqlalchemy.orm import relationship
from app.database import Base


class EnvironmentalMeasurement(Base):
    __tablename__ = "environmental_measurements"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # Foreign keys
    locationId = Column("location_id", Integer, ForeignKey("locations.id", ondelete="SET NULL"), nullable=True, index=True)
    environmentalFactorId = Column("environmental_factor_id", Integer, ForeignKey("environmental_factors.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Measurement data
    measurementValue = Column("measurement_value", Numeric(10, 2), nullable=False)
    measurementTime = Column("measurement_time", DateTime(timezone=True), server_default=func.now(), nullable=False)
    notes = Column(String(1000), nullable=True)
    
    # Timestamps
    createdAt = Column("created_at", DateTime(timezone=True), server_default=func.now(), nullable=False)
    updatedAt = Column("updated_at", DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Multi-tenancy support
    tenant_id = Column(String(36), nullable=False, index=True)
    
    # Relationships
    location = relationship("Location", back_populates="environmentalMeasurements")
    environmentalFactor = relationship("EnvironmentalFactor", back_populates="measurements")
    
    # Indexes for performance
    __table_args__ = (
        Index('idx_env_measurements_location', 'location_id'),
        Index('idx_env_measurements_factor', 'environmental_factor_id'),
        Index('idx_env_measurements_time', 'measurement_time'),
        Index('idx_env_measurements_tenant', 'tenant_id'),
        Index('idx_env_measurements_location_factor', 'location_id', 'environmental_factor_id'),
    )
    
    def __repr__(self):
        return f"<EnvironmentalMeasurement(id={self.id}, factorId={self.environmentalFactorId}, value={self.measurementValue})>"
