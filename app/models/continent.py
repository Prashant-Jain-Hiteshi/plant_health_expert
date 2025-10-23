from sqlalchemy import Column, Integer, String, Text, DateTime, Numeric, Index
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class Continent(Base):
    __tablename__ = "continents"

    # Primary key with custom column name mapping
    id = Column("continent_id", Integer, primary_key=True, index=True, autoincrement=True)
    
    # Core fields with column name mapping
    name = Column("continent_name", String(50), nullable=False)
    continentCode = Column("continent_code", String(2), nullable=True)
    areaSqKm = Column("area_sq_km", Numeric(12, 2), nullable=True)
    description = Column(Text, nullable=True)
    createdAt = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updatedAt = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Multi-tenancy support
    tenant_id = Column(String(36), nullable=False, index=True)

    # Relationships
    countries = relationship("Country", back_populates="continent", cascade="all, delete-orphan")

    # Indexes for performance
    __table_args__ = (
        Index('idx_continents_name_tenant', 'continent_name', 'tenant_id', unique=True),
        Index('idx_continents_tenant', 'tenant_id'),
        Index('idx_continents_code', 'continent_code'),
    )

    def __repr__(self):
        return f"<Continent(id={self.id}, name='{self.name}', code='{self.continentCode}')>"
