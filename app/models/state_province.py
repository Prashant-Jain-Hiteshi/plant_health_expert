from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Numeric, BigInteger, Boolean, Index
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class StateProvince(Base):
    __tablename__ = "states_provinces"

    # Primary key with custom column name mapping
    id = Column("state_province_id", Integer, primary_key=True, index=True, autoincrement=True)
    
    # Foreign key relationships
    countryId = Column("country_id", Integer, ForeignKey("countries.country_id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Core fields with column name mapping
    name = Column("state_province_name", String(100), nullable=False)
    stateCode = Column("state_code", String(10), nullable=True)
    stateType = Column("state_type", String(20), nullable=True)
    capitalCity = Column("capital_city", String(100), nullable=True)
    areaSqKm = Column("area_sq_km", Numeric(12, 2), nullable=True)
    population = Column(BigInteger, nullable=True)
    latitude = Column(Numeric(10, 8), nullable=True)
    longitude = Column(Numeric(11, 8), nullable=True)
    isActive = Column("is_active", Boolean, nullable=False, default=True)
    createdAt = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updatedAt = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Multi-tenancy support
    tenant_id = Column(String(36), nullable=False, index=True)

    # Relationships
    country = relationship("Country", back_populates="stateProvinces")
    districts = relationship("District", back_populates="stateProvince", cascade="all, delete-orphan")
    cities = relationship("City", back_populates="stateProvince", cascade="all, delete-orphan")

    # Indexes and constraints
    __table_args__ = (
        Index('idx_states_country_name_tenant', 'country_id', 'state_province_name', 'tenant_id', unique=True),
        Index('idx_states_country', 'country_id'),
        Index('idx_states_tenant', 'tenant_id'),
        Index('idx_states_code', 'state_code'),
        Index('idx_states_active', 'is_active'),
    )

    def __repr__(self):
        return f"<StateProvince(id={self.id}, name='{self.name}', code='{self.stateCode}')>"
