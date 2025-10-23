from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Numeric, Boolean, JSON, Index
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class City(Base):
    __tablename__ = "cities_towns"

    # Primary key with custom column name mapping
    id = Column("city_id", Integer, primary_key=True, index=True, autoincrement=True)
    
    # Multiple foreign key relationships (as per NestJS schema)
    districtId = Column("district_id", Integer, ForeignKey("districts_counties.district_id", ondelete="CASCADE"), nullable=False, index=True)
    stateProvinceId = Column("state_province_id", Integer, ForeignKey("states_provinces.state_province_id", ondelete="CASCADE"), nullable=False, index=True)
    countryId = Column("country_id", Integer, ForeignKey("countries.country_id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Core fields with column name mapping
    name = Column("city_name", String(100), nullable=False)
    cityType = Column("city_type", String(20), nullable=True)
    areaSqKm = Column("area_sq_km", Numeric(10, 2), nullable=True)
    population = Column(Integer, nullable=True)
    latitude = Column(Numeric(10, 8), nullable=True)
    longitude = Column(Numeric(11, 8), nullable=True)
    elevationMeters = Column("elevation_meters", Numeric(6, 2), nullable=True)
    postalCodes = Column("postal_codes", JSON, nullable=True)
    isActive = Column("is_active", Boolean, nullable=False, default=True)
    createdAt = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updatedAt = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Multi-tenancy support
    tenant_id = Column(String(36), nullable=False, index=True)

    # Relationships
    district = relationship("District", back_populates="cities")
    stateProvince = relationship("StateProvince", back_populates="cities")
    country = relationship("Country", back_populates="cities")
    locations = relationship("Location", back_populates="city", cascade="all, delete-orphan")

    # Indexes and constraints
    __table_args__ = (
        Index('idx_cities_district_name_tenant', 'district_id', 'city_name', 'tenant_id', unique=True),
        Index('idx_cities_district', 'district_id'),
        Index('idx_cities_state', 'state_province_id'),
        Index('idx_cities_country', 'country_id'),
        Index('idx_cities_tenant', 'tenant_id'),
        Index('idx_cities_coordinates', 'latitude', 'longitude'),
        Index('idx_cities_active', 'is_active'),
    )

    def __repr__(self):
        return f"<City(id={self.id}, name='{self.name}', lat={self.latitude}, lng={self.longitude})>"
