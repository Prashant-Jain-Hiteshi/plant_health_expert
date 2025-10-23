from sqlalchemy import Column, Integer, String, DateTime, Numeric, ForeignKey, func, Index
from sqlalchemy.orm import relationship
from app.database import Base


class Pollutant(Base):
    __tablename__ = "pollutants"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # Foreign keys
    pollutionSourceId = Column("pollution_source_id", Integer, ForeignKey("pollution_sources.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Pollutant details
    pollutantName = Column("pollutant_name", String(200), nullable=False)
    concentration = Column(Numeric(10, 4), nullable=True)  # Using Decimal(10, 4) as in Prisma schema
    unit = Column(String(50), nullable=True)
    toxicityLevel = Column("toxicity_level", String(50), nullable=True)
    
    # Timestamps
    createdAt = Column("created_at", DateTime(timezone=True), server_default=func.now(), nullable=False)
    updatedAt = Column("updated_at", DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Multi-tenancy support
    tenant_id = Column(String(36), nullable=False, index=True)
    
    # Relationships
    pollutionSource = relationship("PollutionSource", back_populates="pollutants")
    
    # Indexes for performance
    __table_args__ = (
        Index('idx_pollutants_source', 'pollution_source_id'),
        Index('idx_pollutants_tenant', 'tenant_id'),
        Index('idx_pollutants_name', 'pollutant_name'),
        Index('idx_pollutants_toxicity', 'toxicity_level'),
    )
    
    def __repr__(self):
        return f"<Pollutant(id={self.id}, pollutantName='{self.pollutantName}', sourceId={self.pollutionSourceId})>"
