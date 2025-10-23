from sqlalchemy import Column, Integer, String, Numeric, Boolean, DateTime, ForeignKey, func, Index
from sqlalchemy.orm import relationship
from app.database import Base


class AlertThreshold(Base):
    __tablename__ = "alert_thresholds"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # Foreign keys
    environmentalFactorId = Column("environmental_factor_id", Integer, ForeignKey("environmental_factors.id", ondelete="SET NULL"), nullable=True, index=True)
    
    # Threshold configuration
    thresholdType = Column("threshold_type", String(100), nullable=False)
    minValue = Column("min_value", Numeric(10, 2), nullable=True)  # Decimal precision as in Prisma
    maxValue = Column("max_value", Numeric(10, 2), nullable=True)  # Decimal precision as in Prisma
    severity = Column(String(50), nullable=False)  # low, medium, high, critical
    notificationMessage = Column("notification_message", String(500), nullable=True)
    isActive = Column("is_active", Boolean, default=True, nullable=False)
    
    # Timestamps
    createdAt = Column("created_at", DateTime(timezone=True), server_default=func.now(), nullable=False)
    updatedAt = Column("updated_at", DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Multi-tenancy support
    tenant_id = Column(String(36), nullable=False, index=True)
    
    # Relationships
    environmentalFactor = relationship("EnvironmentalFactor", back_populates="alertThresholds")
    generatedAlerts = relationship("GeneratedAlert", back_populates="alertThreshold", cascade="all, delete-orphan")
    
    # Indexes for performance
    __table_args__ = (
        Index('idx_alert_thresholds_factor', 'environmental_factor_id'),
        Index('idx_alert_thresholds_tenant', 'tenant_id'),
        Index('idx_alert_thresholds_type', 'threshold_type'),
        Index('idx_alert_thresholds_severity', 'severity'),
        Index('idx_alert_thresholds_active', 'is_active'),
    )
    
    def __repr__(self):
        return f"<AlertThreshold(id={self.id}, thresholdType='{self.thresholdType}', severity='{self.severity}')>"
