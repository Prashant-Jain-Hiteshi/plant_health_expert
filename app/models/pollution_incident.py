from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, func, Index
from sqlalchemy.orm import relationship
from app.database import Base


class PollutionIncident(Base):
    __tablename__ = "pollution_incidents"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # Foreign keys
    locationId = Column("location_id", Integer, ForeignKey("locations.id", ondelete="SET NULL"), nullable=True, index=True)
    
    # Incident details
    incidentDate = Column("incident_date", DateTime(timezone=True), nullable=False)
    incidentType = Column("incident_type", String(100), nullable=False)
    severity = Column(String(50), nullable=True)
    description = Column(String(2000), nullable=True)
    reportedBy = Column("reported_by", String(200), nullable=True)
    resolutionDate = Column("resolution_date", DateTime(timezone=True), nullable=True)
    
    # Timestamps
    createdAt = Column("created_at", DateTime(timezone=True), server_default=func.now(), nullable=False)
    updatedAt = Column("updated_at", DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Multi-tenancy support
    tenant_id = Column(String(36), nullable=False, index=True)
    
    # Relationships
    location = relationship("Location", back_populates="pollutionIncidents")
    pollutionSources = relationship("PollutionSource", back_populates="pollutionIncident", cascade="all, delete-orphan")
    
    # Indexes for performance
    __table_args__ = (
        Index('idx_pollution_incidents_location', 'location_id'),
        Index('idx_pollution_incidents_date', 'incident_date'),
        Index('idx_pollution_incidents_tenant', 'tenant_id'),
        Index('idx_pollution_incidents_type', 'incident_type'),
        Index('idx_pollution_incidents_severity', 'severity'),
    )
    
    def __repr__(self):
        return f"<PollutionIncident(id={self.id}, incidentType='{self.incidentType}', incidentDate={self.incidentDate})>"
