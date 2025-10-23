from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Numeric, Index
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class Location(Base):
    __tablename__ = "locations"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    latitude = Column(Numeric(10, 8), nullable=True)
    longitude = Column(Numeric(11, 8), nullable=True)
    altitude = Column(Numeric(8, 2), nullable=True)
    createdAt = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updatedAt = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Geographic hierarchy relationship
    cityId = Column("city_id", Integer, ForeignKey("cities_towns.city_id", ondelete="SET NULL"), nullable=True, index=True)
    
    # Multi-tenancy support
    tenant_id = Column(String(36), nullable=False, index=True)

    # Relationships
    city = relationship("City", back_populates="locations")
    
    # Existing relationships (from NestJS schema)
    individual_plants = relationship("IndividualPlant", back_populates="location")
    
    # Environmental relationships
    environmentalMeasurements = relationship("EnvironmentalMeasurement", back_populates="location", cascade="all, delete-orphan")
    
    # Weather & Pollution relationships
    weatherEvents = relationship("WeatherEvent", back_populates="location", cascade="all, delete-orphan")
    pollutionIncidents = relationship("PollutionIncident", back_populates="location", cascade="all, delete-orphan")
    
    # Placeholder relationships for future implementation

    # Indexes for performance
    __table_args__ = (
        Index('idx_locations_city_tenant', 'city_id', 'tenant_id'),
        Index('idx_locations_name_tenant', 'name', 'tenant_id'),
        Index('idx_locations_coordinates', 'latitude', 'longitude'),
        Index('idx_locations_tenant', 'tenant_id'),
    )

    def __repr__(self):
        return f"<Location(id={self.id}, name='{self.name}', city_id={self.cityId})>"
