import logging
from typing import List, Optional, Tuple, Dict, Any
from uuid import UUID
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import and_, or_, func, desc
from sqlalchemy.exc import IntegrityError

from app.models.alert_threshold import AlertThreshold
from app.models.generated_alert import GeneratedAlert
from app.models.environmental_factor import EnvironmentalFactor
from app.models.user import User

logger = logging.getLogger(__name__)


class AlertsRepository:
    def __init__(self, db: Session):
        self.db = db

    # ==================== ALERT THRESHOLD METHODS ====================

    def create_alert_threshold(self, threshold_data: Dict[str, Any], tenant_id: UUID) -> AlertThreshold:
        """Create a new alert threshold"""
        threshold_data["tenant_id"] = str(tenant_id)
        alert_threshold = AlertThreshold(**threshold_data)
        self.db.add(alert_threshold)
        self.db.commit()
        self.db.refresh(alert_threshold)
        return alert_threshold

    def get_all_alert_thresholds(
        self, 
        tenant_id: UUID,
        factor_id: Optional[int] = None
    ) -> List[AlertThreshold]:
        """Get all alert thresholds with filtering"""
        query = self.db.query(AlertThreshold).filter(
            AlertThreshold.tenant_id == str(tenant_id)
        )
        
        # Apply factor filter
        if factor_id:
            query = query.filter(AlertThreshold.environmentalFactorId == factor_id)
        
        # Apply ordering and load relationships
        data = query.options(
            joinedload(AlertThreshold.environmentalFactor)
        ).order_by(desc(AlertThreshold.createdAt)).all()
        
        return data

    def get_alert_threshold_by_id(self, threshold_id: int, tenant_id: UUID) -> Optional[AlertThreshold]:
        """Get alert threshold by ID with relationships"""
        return self.db.query(AlertThreshold).filter(
            and_(
                AlertThreshold.id == threshold_id,
                AlertThreshold.tenant_id == str(tenant_id)
            )
        ).options(
            joinedload(AlertThreshold.environmentalFactor)
        ).first()

    def update_alert_threshold(self, threshold_id: int, update_data: Dict[str, Any], tenant_id: UUID) -> AlertThreshold:
        """Update alert threshold"""
        alert_threshold = self.get_alert_threshold_by_id(threshold_id, tenant_id)
        if alert_threshold:
            for key, value in update_data.items():
                setattr(alert_threshold, key, value)
            self.db.commit()
            self.db.refresh(alert_threshold)
        return alert_threshold

    def delete_alert_threshold(self, threshold_id: int, tenant_id: UUID) -> bool:
        """Delete alert threshold"""
        alert_threshold = self.get_alert_threshold_by_id(threshold_id, tenant_id)
        if alert_threshold:
            self.db.delete(alert_threshold)
            self.db.commit()
            return True
        return False

    # ==================== GENERATED ALERT METHODS ====================

    def create_generated_alert(self, alert_data: Dict[str, Any], tenant_id: UUID) -> GeneratedAlert:
        """Create a new generated alert"""
        alert_data["tenant_id"] = str(tenant_id)
        generated_alert = GeneratedAlert(**alert_data)
        self.db.add(generated_alert)
        self.db.commit()
        self.db.refresh(generated_alert)
        return generated_alert

    def get_all_generated_alerts(
        self, 
        tenant_id: UUID, 
        skip: int = 0, 
        take: int = 50,
        status: Optional[str] = None,
        severity: Optional[str] = None
    ) -> Tuple[List[GeneratedAlert], int]:
        """Get all generated alerts with filtering and pagination"""
        query = self.db.query(GeneratedAlert).filter(
            GeneratedAlert.tenant_id == str(tenant_id)
        )
        
        # Apply filters
        if status:
            query = query.filter(GeneratedAlert.status == status)
        if severity:
            query = query.filter(GeneratedAlert.severity == severity)
        
        # Get total count
        total = query.count()
        
        # Apply pagination and ordering
        data = query.options(
            joinedload(GeneratedAlert.alertThreshold).joinedload(AlertThreshold.environmentalFactor),
            joinedload(GeneratedAlert.acknowledgedByUser)
        ).order_by(desc(GeneratedAlert.triggeredAt)).offset(skip).limit(take).all()
        
        return data, total

    def get_generated_alert_by_id(self, alert_id: int, tenant_id: UUID) -> Optional[GeneratedAlert]:
        """Get generated alert by ID with relationships"""
        return self.db.query(GeneratedAlert).filter(
            and_(
                GeneratedAlert.id == alert_id,
                GeneratedAlert.tenant_id == str(tenant_id)
            )
        ).options(
            joinedload(GeneratedAlert.alertThreshold).joinedload(AlertThreshold.environmentalFactor),
            joinedload(GeneratedAlert.acknowledgedByUser)
        ).first()

    def update_generated_alert(self, alert_id: int, update_data: Dict[str, Any], tenant_id: UUID) -> GeneratedAlert:
        """Update generated alert"""
        generated_alert = self.get_generated_alert_by_id(alert_id, tenant_id)
        if generated_alert:
            for key, value in update_data.items():
                setattr(generated_alert, key, value)
            self.db.commit()
            self.db.refresh(generated_alert)
        return generated_alert

    def acknowledge_alert(self, alert_id: int, user_id: UUID, tenant_id: UUID, notes: Optional[str] = None) -> GeneratedAlert:
        """Acknowledge an alert"""
        from datetime import datetime
        
        update_data = {
            "status": "acknowledged",
            "acknowledgedBy": user_id,
            "acknowledgedAt": datetime.utcnow(),
        }
        if notes:
            update_data["notes"] = notes
            
        return self.update_generated_alert(alert_id, update_data, tenant_id)

    def resolve_alert(self, alert_id: int, tenant_id: UUID, notes: Optional[str] = None) -> GeneratedAlert:
        """Resolve an alert"""
        from datetime import datetime
        
        update_data = {
            "status": "resolved",
            "resolvedAt": datetime.utcnow(),
        }
        if notes:
            update_data["notes"] = notes
            
        return self.update_generated_alert(alert_id, update_data, tenant_id)

    # ==================== VALIDATION METHODS ====================

    def environmental_factor_exists(self, factor_id: int, tenant_id: UUID) -> bool:
        """Check if environmental factor exists"""
        return self.db.query(EnvironmentalFactor).filter(
            and_(
                EnvironmentalFactor.id == factor_id,
                EnvironmentalFactor.tenant_id == str(tenant_id)
            )
        ).first() is not None

    def alert_threshold_exists(self, threshold_id: int, tenant_id: UUID) -> bool:
        """Check if alert threshold exists"""
        return self.db.query(AlertThreshold).filter(
            and_(
                AlertThreshold.id == threshold_id,
                AlertThreshold.tenant_id == str(tenant_id)
            )
        ).first() is not None

    def user_exists(self, user_id: UUID, tenant_id: UUID) -> bool:
        """Check if user exists"""
        return self.db.query(User).filter(
            and_(
                User.id == user_id,
                User.tenant_id == str(tenant_id)
            )
        ).first() is not None

    # ==================== COUNT METHODS ====================

    def get_alert_threshold_counts(self, alert_threshold: AlertThreshold, tenant_id: UUID) -> Dict[str, int]:
        """Get counts for related entities"""
        generated_alerts_count = self.db.query(func.count(GeneratedAlert.id)).filter(
            and_(
                GeneratedAlert.alertThresholdId == alert_threshold.id,
                GeneratedAlert.tenant_id == str(tenant_id)
            )
        ).scalar() or 0
        
        return {
            "generatedAlerts": generated_alerts_count
        }

    # ==================== STATISTICS METHODS ====================

    def get_alert_statistics(self, tenant_id: UUID) -> Dict[str, Any]:
        """Get comprehensive alert statistics"""
        # Get counts by status
        open_count = self.db.query(func.count(GeneratedAlert.id)).filter(
            and_(
                GeneratedAlert.tenant_id == str(tenant_id),
                GeneratedAlert.status == 'open'
            )
        ).scalar() or 0
        
        acknowledged_count = self.db.query(func.count(GeneratedAlert.id)).filter(
            and_(
                GeneratedAlert.tenant_id == str(tenant_id),
                GeneratedAlert.status == 'acknowledged'
            )
        ).scalar() or 0
        
        resolved_count = self.db.query(func.count(GeneratedAlert.id)).filter(
            and_(
                GeneratedAlert.tenant_id == str(tenant_id),
                GeneratedAlert.status == 'resolved'
            )
        ).scalar() or 0
        
        # Get counts by severity for active alerts (open + acknowledged)
        severity_counts = self.db.query(
            GeneratedAlert.severity,
            func.count(GeneratedAlert.id)
        ).filter(
            and_(
                GeneratedAlert.tenant_id == str(tenant_id),
                GeneratedAlert.status.in_(['open', 'acknowledged'])
            )
        ).group_by(GeneratedAlert.severity).all()
        
        # Convert to dictionary
        by_severity = {severity: count for severity, count in severity_counts}
        
        return {
            "open": open_count,
            "acknowledged": acknowledged_count,
            "resolved": resolved_count,
            "total": open_count + acknowledged_count + resolved_count,
            "bySeverity": by_severity
        }

    def get_alert_dashboard_data(self, tenant_id: UUID) -> Dict[str, Any]:
        """Get comprehensive dashboard data"""
        # Get threshold counts
        total_thresholds = self.db.query(func.count(AlertThreshold.id)).filter(
            AlertThreshold.tenant_id == str(tenant_id)
        ).scalar() or 0
        
        active_thresholds = self.db.query(func.count(AlertThreshold.id)).filter(
            and_(
                AlertThreshold.tenant_id == str(tenant_id),
                AlertThreshold.isActive == True
            )
        ).scalar() or 0
        
        # Get recent alerts (last 10)
        recent_alerts = self.db.query(GeneratedAlert).filter(
            GeneratedAlert.tenant_id == str(tenant_id)
        ).options(
            joinedload(GeneratedAlert.alertThreshold),
            joinedload(GeneratedAlert.acknowledgedByUser)
        ).order_by(desc(GeneratedAlert.triggeredAt)).limit(10).all()
        
        # Get critical alerts (high and critical severity, open status)
        critical_alerts = self.db.query(GeneratedAlert).filter(
            and_(
                GeneratedAlert.tenant_id == str(tenant_id),
                GeneratedAlert.severity.in_(['high', 'critical']),
                GeneratedAlert.status == 'open'
            )
        ).options(
            joinedload(GeneratedAlert.alertThreshold),
            joinedload(GeneratedAlert.acknowledgedByUser)
        ).order_by(desc(GeneratedAlert.triggeredAt)).limit(5).all()
        
        # Get alert statistics
        alert_stats = self.get_alert_statistics(tenant_id)
        
        return {
            "totalThresholds": total_thresholds,
            "activeThresholds": active_thresholds,
            "inactiveThresholds": total_thresholds - active_thresholds,
            "recentAlerts": recent_alerts,
            "alertStats": alert_stats,
            "criticalAlerts": critical_alerts
        }

    def get_alert_summary(self, tenant_id: UUID) -> Dict[str, Any]:
        """Get alert summary with trends"""
        # Get total alerts
        total_alerts = self.db.query(func.count(GeneratedAlert.id)).filter(
            GeneratedAlert.tenant_id == str(tenant_id)
        ).scalar() or 0
        
        # Get alerts by status
        status_counts = self.db.query(
            GeneratedAlert.status,
            func.count(GeneratedAlert.id)
        ).filter(
            GeneratedAlert.tenant_id == str(tenant_id)
        ).group_by(GeneratedAlert.status).all()
        
        # Get alerts by severity
        severity_counts = self.db.query(
            GeneratedAlert.severity,
            func.count(GeneratedAlert.id)
        ).filter(
            GeneratedAlert.tenant_id == str(tenant_id)
        ).group_by(GeneratedAlert.severity).all()
        
        # Get alerts by type
        type_counts = self.db.query(
            GeneratedAlert.alertType,
            func.count(GeneratedAlert.id)
        ).filter(
            GeneratedAlert.tenant_id == str(tenant_id)
        ).group_by(GeneratedAlert.alertType).all()
        
        return {
            "totalAlerts": total_alerts,
            "alertsByStatus": {status: count for status, count in status_counts},
            "alertsBySeverity": {severity: count for severity, count in severity_counts},
            "alertsByType": {alert_type: count for alert_type, count in type_counts},
            "recentTrends": []  # Can be implemented later for time-based trends
        }
