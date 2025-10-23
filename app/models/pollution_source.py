from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, func, Index
from sqlalchemy.orm import relationship
from app.database import Base


class PollutionSource(Base):
    __tablename__ = "pollution_sources"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # Foreign keys
    pollutionIncidentId = Column("pollution_incident_id", Integer, ForeignKey("pollution_incidents.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Source details
    sourceName = Column("source_name", String(200), nullable=False)
    sourceType = Column("source_type", String(100), nullable=True)
    description = Column(String(2000), nullable=True)
    
    # Timestamps
    createdAt = Column("created_at", DateTime(timezone=True), server_default=func.now(), nullable=False)
    updatedAt = Column("updated_at", DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Multi-tenancy support
    tenant_id = Column(String(36), nullable=False, index=True)
    
    # Relationships
    pollutionIncident = relationship("PollutionIncident", back_populates="pollutionSources")
    pollutants = relationship("Pollutant", back_populates="pollutionSource", cascade="all, delete-orphan")
    
    # Indexes for performance
    __table_args__ = (
        Index('idx_pollution_sources_incident', 'pollution_incident_id'),
        Index('idx_pollution_sources_tenant', 'tenant_id'),
        Index('idx_pollution_sources_type', 'source_type'),
    )
    
    def __repr__(self):
        return f"<PollutionSource(id={self.id}, sourceName='{self.sourceName}', incidentId={self.pollutionIncidentId})>"
