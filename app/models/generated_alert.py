from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, func, Index, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.database import Base


class GeneratedAlert(Base):
    __tablename__ = "generated_alerts"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # Foreign keys
    alertThresholdId = Column("alert_threshold_id", Integer, ForeignKey("alert_thresholds.id", ondelete="SET NULL"), nullable=True, index=True)
    acknowledgedBy = Column("acknowledged_by", UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    
    # Alert details
    alertType = Column("alert_type", String(100), nullable=False)
    severity = Column(String(50), nullable=False)  # low, medium, high, critical
    message = Column(String(1000), nullable=False)
    relatedEntityType = Column("related_entity_type", String(100), nullable=True)
    relatedEntityId = Column("related_entity_id", Integer, nullable=True)
    
    # Alert lifecycle
    triggeredAt = Column("triggered_at", DateTime(timezone=True), server_default=func.now(), nullable=False)
    status = Column(String(50), default="open", nullable=False)  # open, acknowledged, resolved
    acknowledgedAt = Column("acknowledged_at", DateTime(timezone=True), nullable=True)
    resolvedAt = Column("resolved_at", DateTime(timezone=True), nullable=True)
    notes = Column(String(2000), nullable=True)
    
    # Timestamps
    createdAt = Column("created_at", DateTime(timezone=True), server_default=func.now(), nullable=False)
    updatedAt = Column("updated_at", DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Multi-tenancy support
    tenant_id = Column(String(36), nullable=False, index=True)
    
    # Relationships
    alertThreshold = relationship("AlertThreshold", back_populates="generatedAlerts")
    acknowledgedByUser = relationship("User", back_populates="acknowledgedAlerts")
    
    # Indexes for performance
    __table_args__ = (
        Index('idx_generated_alerts_threshold', 'alert_threshold_id'),
        Index('idx_generated_alerts_status', 'status'),
        Index('idx_generated_alerts_triggered', 'triggered_at'),
        Index('idx_generated_alerts_acknowledged_by', 'acknowledged_by'),
        Index('idx_generated_alerts_tenant', 'tenant_id'),
        Index('idx_generated_alerts_severity', 'severity'),
        Index('idx_generated_alerts_type', 'alert_type'),
    )
    
    def __repr__(self):
        return f"<GeneratedAlert(id={self.id}, alertType='{self.alertType}', status='{self.status}')>"
