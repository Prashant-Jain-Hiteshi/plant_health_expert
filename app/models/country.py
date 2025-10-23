from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Numeric, BigInteger, Boolean, Index
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class Country(Base):
    __tablename__ = "countries"

    # Primary key with custom column name mapping
    id = Column("country_id", Integer, primary_key=True, index=True, autoincrement=True)
    
    # Foreign key relationships
    continentId = Column("continent_id", Integer, ForeignKey("continents.continent_id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Core fields with column name mapping
    name = Column("country_name", String(100), nullable=False)
    countryCodeIso2 = Column("country_code_iso2", String(2), nullable=True)
    countryCodeIso3 = Column("country_code_iso3", String(3), nullable=True)
    countryCodeNumeric = Column("country_code_numeric", String(3), nullable=True)
    capitalCity = Column("capital_city", String(100), nullable=True)
    currencyCode = Column("currency_code", String(3), nullable=True)
    phoneCode = Column("phone_code", String(10), nullable=True)
    areaSqKm = Column("area_sq_km", Numeric(12, 2), nullable=True)
    population = Column(BigInteger, nullable=True)
    latitude = Column(Numeric(10, 8), nullable=True)
    longitude = Column(Numeric(11, 8), nullable=True)
    timezone = Column(String(50), nullable=True)
    isActive = Column("is_active", Boolean, nullable=False, default=True)
    createdAt = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updatedAt = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Multi-tenancy support
    tenant_id = Column(String(36), nullable=False, index=True)

    # Relationships
    continent = relationship("Continent", back_populates="countries")
    stateProvinces = relationship("StateProvince", back_populates="country", cascade="all, delete-orphan")
    cities = relationship("City", back_populates="country", cascade="all, delete-orphan")

    # Indexes and constraints
    __table_args__ = (
        Index('idx_countries_continent_name_tenant', 'continent_id', 'country_name', 'tenant_id', unique=True),
        Index('idx_countries_continent', 'continent_id'),
        Index('idx_countries_tenant', 'tenant_id'),
        Index('idx_countries_iso2', 'country_code_iso2'),
        Index('idx_countries_iso3', 'country_code_iso3'),
        Index('idx_countries_active', 'is_active'),
    )

    def __repr__(self):
        return f"<Country(id={self.id}, name='{self.name}', iso2='{self.countryCodeIso2}')>"
