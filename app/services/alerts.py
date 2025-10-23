import logging
from typing import List, Dict, Any, Optional
from uuid import UUID
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.repositories.alerts import AlertsRepository
from app.schemas.alerts import (
    CreateAlertThresholdDto, UpdateAlertThresholdDto, AlertThresholdResponse, AlertThresholdCount,
    CreateGeneratedAlertDto, AcknowledgeAlertDto, ResolveAlertDto, GeneratedAlertResponse, GeneratedAlertPaginatedResponse,
    AlertStatisticsResponse, AlertDashboardResponse
)
from app.utils.exceptions import (
    TaxonomyNotFoundException,
    TaxonomyValidationException
)

logger = logging.getLogger(__name__)


class AlertsService:
    def __init__(self, db: Session):
        self.db = db
        self.repository = AlertsRepository(db)

    # ==================== ALERT THRESHOLD METHODS ====================

    def createThreshold(self, data: CreateAlertThresholdDto, tenant_id: UUID) -> AlertThresholdResponse:
        try:
            logger.debug(f"🚨 Creating alert threshold with data: {data.model_dump()}")
            
            # Validate environmental factor exists if provided
            if data.environmentalFactorId and not self.repository.environmental_factor_exists(data.environmentalFactorId, tenant_id):
                raise TaxonomyNotFoundException(f"Environmental factor with ID {data.environmentalFactorId} not found")
            
            # Validate threshold values
            if data.minValue is not None and data.maxValue is not None:
                if data.minValue >= data.maxValue:
                    raise TaxonomyValidationException("Minimum value must be less than maximum value")
            
            threshold_data = data.model_dump()
            alert_threshold = self.repository.create_alert_threshold(threshold_data, tenant_id)
            
            logger.info(f"✅ Created alert threshold: {alert_threshold.thresholdType} (ID: {alert_threshold.id})")
            return self._build_threshold_response(alert_threshold, tenant_id)
            
        except Exception as e:
            logger.error(f"❌ Error creating alert threshold: {str(e)}")
            raise

    def findAllThresholds(self, params: Optional[Dict[str, Any]], tenant_id: UUID) -> List[AlertThresholdResponse]:
        try:
            factor_id = params.get('factorId') if params else None
            
            logger.debug(f"🔍 Fetching alert thresholds - factorId: {factor_id}")
            
            data = self.repository.get_all_alert_thresholds(tenant_id, factor_id)
            
            threshold_responses = [self._build_threshold_response(threshold, tenant_id) for threshold in data]
            
            logger.info(f"✅ Found {len(threshold_responses)} alert thresholds")
            
            return threshold_responses
        except Exception as e:
            logger.error(f"❌ Error fetching alert thresholds: {str(e)}")
            raise

    def findThresholdById(self, threshold_id: int, tenant_id: UUID) -> AlertThresholdResponse:
        try:
            alert_threshold = self.repository.get_alert_threshold_by_id(threshold_id, tenant_id)
            if not alert_threshold:
                raise TaxonomyNotFoundException(f"Alert threshold with ID {threshold_id} not found")
            return self._build_threshold_response(alert_threshold, tenant_id)
        except Exception as e:
            logger.error(f"❌ Error fetching alert threshold {threshold_id}: {str(e)}")
            raise

    def updateThreshold(self, threshold_id: int, data: UpdateAlertThresholdDto, tenant_id: UUID) -> AlertThresholdResponse:
        try:
            existing_threshold = self.repository.get_alert_threshold_by_id(threshold_id, tenant_id)
            if not existing_threshold:
                raise TaxonomyNotFoundException(f"Alert threshold with ID {threshold_id} not found")
            
            # Validate environmental factor exists if being updated
            if data.environmentalFactorId and not self.repository.environmental_factor_exists(data.environmentalFactorId, tenant_id):
                raise TaxonomyNotFoundException(f"Environmental factor with ID {data.environmentalFactorId} not found")
            
            # Validate threshold values
            update_data = data.model_dump(exclude_unset=True)
            min_val = update_data.get('minValue', existing_threshold.minValue)
            max_val = update_data.get('maxValue', existing_threshold.maxValue)
            
            if min_val is not None and max_val is not None:
                if min_val >= max_val:
                    raise TaxonomyValidationException("Minimum value must be less than maximum value")
            
            alert_threshold = self.repository.update_alert_threshold(threshold_id, update_data, tenant_id)
            
            logger.info(f"✅ Updated alert threshold ID: {alert_threshold.id}")
            return self._build_threshold_response(alert_threshold, tenant_id)
        except Exception as e:
            logger.error(f"❌ Error updating alert threshold {threshold_id}: {str(e)}")
            raise

    def deleteThreshold(self, threshold_id: int, tenant_id: UUID) -> Dict[str, Any]:
        try:
            existing_threshold = self.repository.get_alert_threshold_by_id(threshold_id, tenant_id)
            if not existing_threshold:
                raise TaxonomyNotFoundException(f"Alert threshold with ID {threshold_id} not found")
            
            success = self.repository.delete_alert_threshold(threshold_id, tenant_id)
            if not success:
                raise TaxonomyNotFoundException(f"Alert threshold with ID {threshold_id} not found")
            
            logger.info(f"✅ Deleted alert threshold ID: {threshold_id}")
            return {"message": "Alert threshold deleted successfully"}
        except Exception as e:
            logger.error(f"❌ Error deleting alert threshold {threshold_id}: {str(e)}")
            raise

    # ==================== GENERATED ALERT METHODS ====================

    def createAlert(self, data: CreateGeneratedAlertDto, tenant_id: UUID) -> GeneratedAlertResponse:
        try:
            logger.debug(f"🚨 Creating generated alert with data: {data.model_dump()}")
            
            # Validate alert threshold exists if provided
            if data.alertThresholdId and not self.repository.alert_threshold_exists(data.alertThresholdId, tenant_id):
                raise TaxonomyNotFoundException(f"Alert threshold with ID {data.alertThresholdId} not found")
            
            alert_data = data.model_dump()
            generated_alert = self.repository.create_generated_alert(alert_data, tenant_id)
            
            logger.info(f"✅ Created generated alert: {generated_alert.alertType} (ID: {generated_alert.id})")
            return self._build_alert_response(generated_alert)
            
        except Exception as e:
            logger.error(f"❌ Error creating generated alert: {str(e)}")
            raise

    def findAllAlerts(self, params: Optional[Dict[str, Any]], tenant_id: UUID) -> GeneratedAlertPaginatedResponse:
        try:
            skip = params.get('skip', 0) if params else 0
            take = params.get('take', 50) if params else 50
            status = params.get('status') if params else None
            severity = params.get('severity') if params else None
            
            logger.debug(f"🔍 Fetching generated alerts - skip: {skip}, take: {take}, status: {status}, severity: {severity}")
            
            data, total = self.repository.get_all_generated_alerts(tenant_id, skip, take, status, severity)
            
            alert_responses = [self._build_alert_response(alert) for alert in data]
            
            page = (skip // take) + 1 if take > 0 else 1
            total_pages = (total + take - 1) // take if take > 0 else 1
            
            logger.info(f"✅ Found {len(alert_responses)} generated alerts (total: {total})")
            
            return GeneratedAlertPaginatedResponse(
                data=alert_responses,
                total=total,
                page=page,
                pageSize=take,
                totalPages=total_pages
            )
        except Exception as e:
            logger.error(f"❌ Error fetching generated alerts: {str(e)}")
            raise

    def findAlertById(self, alert_id: int, tenant_id: UUID) -> GeneratedAlertResponse:
        try:
            generated_alert = self.repository.get_generated_alert_by_id(alert_id, tenant_id)
            if not generated_alert:
                raise TaxonomyNotFoundException(f"Generated alert with ID {alert_id} not found")
            return self._build_alert_response(generated_alert)
        except Exception as e:
            logger.error(f"❌ Error fetching generated alert {alert_id}: {str(e)}")
            raise

    def acknowledgeAlert(self, alert_id: int, user_id: UUID, tenant_id: UUID, notes: Optional[str] = None) -> GeneratedAlertResponse:
        try:
            existing_alert = self.repository.get_generated_alert_by_id(alert_id, tenant_id)
            if not existing_alert:
                raise TaxonomyNotFoundException(f"Generated alert with ID {alert_id} not found")
            
            # Validate user exists
            if not self.repository.user_exists(user_id, tenant_id):
                raise TaxonomyNotFoundException(f"User with ID {user_id} not found")
            
            # Check if alert can be acknowledged
            if existing_alert.status not in ['open']:
                raise TaxonomyValidationException(f"Alert with status '{existing_alert.status}' cannot be acknowledged")
            
            generated_alert = self.repository.acknowledge_alert(alert_id, user_id, tenant_id, notes)
            
            logger.info(f"✅ Acknowledged alert ID: {alert_id} by user {user_id}")
            return self._build_alert_response(generated_alert)
        except Exception as e:
            logger.error(f"❌ Error acknowledging alert {alert_id}: {str(e)}")
            raise

    def resolveAlert(self, alert_id: int, tenant_id: UUID, notes: Optional[str] = None) -> GeneratedAlertResponse:
        try:
            existing_alert = self.repository.get_generated_alert_by_id(alert_id, tenant_id)
            if not existing_alert:
                raise TaxonomyNotFoundException(f"Generated alert with ID {alert_id} not found")
            
            # Check if alert can be resolved
            if existing_alert.status not in ['open', 'acknowledged']:
                raise TaxonomyValidationException(f"Alert with status '{existing_alert.status}' cannot be resolved")
            
            generated_alert = self.repository.resolve_alert(alert_id, tenant_id, notes)
            
            logger.info(f"✅ Resolved alert ID: {alert_id}")
            return self._build_alert_response(generated_alert)
        except Exception as e:
            logger.error(f"❌ Error resolving alert {alert_id}: {str(e)}")
            raise

    # ==================== STATISTICS METHODS ====================

    def getAlertStats(self, tenant_id: UUID) -> AlertStatisticsResponse:
        try:
            stats_data = self.repository.get_alert_statistics(tenant_id)
            return AlertStatisticsResponse(**stats_data)
        except Exception as e:
            logger.error(f"❌ Error fetching alert statistics: {str(e)}")
            raise

    def getAlertDashboard(self, tenant_id: UUID) -> AlertDashboardResponse:
        try:
            dashboard_data = self.repository.get_alert_dashboard_data(tenant_id)
            
            # Build response with proper nested objects
            response_data = {
                "totalThresholds": dashboard_data["totalThresholds"],
                "activeThresholds": dashboard_data["activeThresholds"],
                "inactiveThresholds": dashboard_data["inactiveThresholds"],
                "recentAlerts": [self._build_alert_response(alert) for alert in dashboard_data["recentAlerts"]],
                "alertStats": AlertStatisticsResponse(**dashboard_data["alertStats"]),
                "criticalAlerts": [self._build_alert_response(alert) for alert in dashboard_data["criticalAlerts"]]
            }
            
            return AlertDashboardResponse(**response_data)
        except Exception as e:
            logger.error(f"❌ Error fetching alert dashboard: {str(e)}")
            raise

    # ==================== HELPER METHODS ====================

    def _build_threshold_response(self, alert_threshold, tenant_id: UUID) -> AlertThresholdResponse:
        """Build AlertThresholdResponse with relationships"""
        counts = self.repository.get_alert_threshold_counts(alert_threshold, tenant_id)
        
        response_data = {
            "id": alert_threshold.id,
            "environmentalFactorId": alert_threshold.environmentalFactorId,
            "thresholdType": alert_threshold.thresholdType,
            "minValue": alert_threshold.minValue,
            "maxValue": alert_threshold.maxValue,
            "severity": alert_threshold.severity,
            "notificationMessage": alert_threshold.notificationMessage,
            "isActive": alert_threshold.isActive,
            "createdAt": alert_threshold.createdAt,
            "updatedAt": alert_threshold.updatedAt,
            "_count": AlertThresholdCount(**counts)
        }
        
        # Add environmental factor info if available
        if hasattr(alert_threshold, 'environmentalFactor') and alert_threshold.environmentalFactor:
            response_data["environmentalFactor"] = {
                "id": alert_threshold.environmentalFactor.id,
                "factorName": alert_threshold.environmentalFactor.factorName,
                "unit": alert_threshold.environmentalFactor.unit,
                "category": alert_threshold.environmentalFactor.category
            }
        
        return AlertThresholdResponse(**response_data)

    def _build_alert_response(self, generated_alert) -> GeneratedAlertResponse:
        """Build GeneratedAlertResponse with relationships"""
        response_data = {
            "id": generated_alert.id,
            "alertThresholdId": generated_alert.alertThresholdId,
            "alertType": generated_alert.alertType,
            "severity": generated_alert.severity,
            "message": generated_alert.message,
            "relatedEntityType": generated_alert.relatedEntityType,
            "relatedEntityId": generated_alert.relatedEntityId,
            "triggeredAt": generated_alert.triggeredAt,
            "status": generated_alert.status,
            "acknowledgedBy": generated_alert.acknowledgedBy,
            "acknowledgedAt": generated_alert.acknowledgedAt,
            "resolvedAt": generated_alert.resolvedAt,
            "notes": generated_alert.notes,
            "createdAt": generated_alert.createdAt,
            "updatedAt": generated_alert.updatedAt
        }
        
        # Add alert threshold info if available
        if hasattr(generated_alert, 'alertThreshold') and generated_alert.alertThreshold:
            threshold_data = {
                "id": generated_alert.alertThreshold.id,
                "thresholdType": generated_alert.alertThreshold.thresholdType,
                "severity": generated_alert.alertThreshold.severity
            }
            
            # Add environmental factor if available
            if hasattr(generated_alert.alertThreshold, 'environmentalFactor') and generated_alert.alertThreshold.environmentalFactor:
                threshold_data["environmentalFactor"] = {
                    "id": generated_alert.alertThreshold.environmentalFactor.id,
                    "factorName": generated_alert.alertThreshold.environmentalFactor.factorName,
                    "unit": generated_alert.alertThreshold.environmentalFactor.unit
                }
            
            response_data["alertThreshold"] = threshold_data
        
        # Add acknowledged by user info if available
        if hasattr(generated_alert, 'acknowledgedByUser') and generated_alert.acknowledgedByUser:
            response_data["acknowledgedByUser"] = {
                "id": generated_alert.acknowledgedByUser.id,
                "email": generated_alert.acknowledgedByUser.email,
                "firstName": generated_alert.acknowledgedByUser.firstName,
                "lastName": generated_alert.acknowledgedByUser.lastName
            }
        
        return GeneratedAlertResponse(**response_data)
