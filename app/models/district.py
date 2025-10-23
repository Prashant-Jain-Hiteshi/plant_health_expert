from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Numeric, Boolean, Index
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class District(Base):
    __tablename__ = "districts_counties"

    # Primary key with custom column name mapping
    id = Column("district_id", Integer, primary_key=True, index=True, autoincrement=True)
    
    # Foreign key relationships
    stateProvinceId = Column("state_province_id", Integer, ForeignKey("states_provinces.state_province_id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Core fields with column name mapping
    name = Column("district_name", String(100), nullable=False)
    districtCode = Column("district_code", String(10), nullable=True)
    districtType = Column("district_type", String(20), nullable=True)
    areaSqKm = Column("area_sq_km", Numeric(10, 2), nullable=True)
    population = Column(Integer, nullable=True)
    latitude = Column(Numeric(10, 8), nullable=True)
    longitude = Column(Numeric(11, 8), nullable=True)
    isActive = Column("is_active", Boolean, nullable=False, default=True)
    createdAt = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updatedAt = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Multi-tenancy support
    tenant_id = Column(String(36), nullable=False, index=True)

    # Relationships
    stateProvince = relationship("StateProvince", back_populates="districts")
    cities = relationship("City", back_populates="district", cascade="all, delete-orphan")

    # Indexes and constraints
    __table_args__ = (
        Index('idx_districts_state_name_tenant', 'state_province_id', 'district_name', 'tenant_id', unique=True),
        Index('idx_districts_state', 'state_province_id'),
        Index('idx_districts_tenant', 'tenant_id'),
        Index('idx_districts_code', 'district_code'),
        Index('idx_districts_active', 'is_active'),
    )

    def __repr__(self):
        return f"<District(id={self.id}, name='{self.name}', code='{self.districtCode}')>"
