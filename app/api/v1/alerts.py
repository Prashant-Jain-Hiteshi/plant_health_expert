import logging
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query, Request
from sqlalchemy.orm import Session

from app.database import get_db
from app.api.deps import get_current_admin
from app.models.user import User
from app.services.alerts import AlertsService
from app.schemas.alerts import (
    CreateAlertThresholdDto, UpdateAlertThresholdDto, AlertThresholdResponse,
    CreateGeneratedAlertDto, AcknowledgeAlertDto, ResolveAlertDto, GeneratedAlertResponse, GeneratedAlertPaginatedResponse,
    AlertStatisticsResponse
)
from app.utils.exceptions import (
    TaxonomyNotFoundException,
    TaxonomyValidationException
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/alerts", tags=["Alerts"])


# ==================== ALERT THRESHOLD ENDPOINTS ====================

@router.post("/thresholds", response_model=AlertThresholdResponse, status_code=status.HTTP_201_CREATED)
def createThreshold(
    data: CreateAlertThresholdDto,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Create alert threshold"""
    try:
        service = AlertsService(db)
        return service.createThreshold(data, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error creating alert threshold: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to create alert threshold: {str(e)}")

@router.get("/thresholds")
def findAllThresholds(
    factorId: Optional[int] = Query(None, description="Filter by environmental factor ID"),
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get all alert thresholds"""
    try:
        service = AlertsService(db)
        params = {"factorId": factorId}
        return service.findAllThresholds(params, current_user.tenant_id)
    except Exception as e:
        logger.error(f"❌ Error fetching alert thresholds: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch alert thresholds")

@router.get("/thresholds/{id}", response_model=AlertThresholdResponse)
def findThresholdById(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get alert threshold by ID"""
    try:
        service = AlertsService(db)
        return service.findThresholdById(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error fetching alert threshold {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch alert threshold")

@router.put("/thresholds/{id}", response_model=AlertThresholdResponse)
def updateThreshold(
    id: int,
    data: UpdateAlertThresholdDto,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Update alert threshold"""
    try:
        service = AlertsService(db)
        return service.updateThreshold(id, data, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error updating alert threshold {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update alert threshold")

@router.delete("/thresholds/{id}")
def deleteThreshold(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Delete alert threshold"""
    try:
        service = AlertsService(db)
        return service.deleteThreshold(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error deleting alert threshold {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to delete alert threshold")


# ==================== GENERATED ALERT ENDPOINTS ====================

@router.post("", response_model=GeneratedAlertResponse, status_code=status.HTTP_201_CREATED)
def createAlert(
    data: CreateGeneratedAlertDto,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Create generated alert"""
    try:
        service = AlertsService(db)
        return service.createAlert(data, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error creating generated alert: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to create generated alert: {str(e)}")

@router.get("", response_model=GeneratedAlertPaginatedResponse)
def findAll(
    skip: Optional[int] = Query(0, ge=0, description="Number of records to skip"),
    take: Optional[int] = Query(50, ge=1, le=10000, description="Number of records to take"),
    status: Optional[str] = Query(None, description="Filter by alert status"),
    severity: Optional[str] = Query(None, description="Filter by alert severity"),
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get all generated alerts"""
    try:
        service = AlertsService(db)
        params = {"skip": skip, "take": take, "status": status, "severity": severity}
        return service.findAllAlerts(params, current_user.tenant_id)
    except Exception as e:
        logger.error(f"❌ Error fetching generated alerts: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch generated alerts")

@router.get("/stats", response_model=AlertStatisticsResponse)
def getStats(
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get alert statistics"""
    try:
        service = AlertsService(db)
        return service.getAlertStats(current_user.tenant_id)
    except Exception as e:
        logger.error(f"❌ Error fetching alert statistics: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch alert statistics")

@router.get("/{id}", response_model=GeneratedAlertResponse)
def findOne(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get alert by ID"""
    try:
        service = AlertsService(db)
        return service.findAlertById(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error fetching generated alert {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch generated alert")

@router.put("/{id}/acknowledge", response_model=GeneratedAlertResponse)
def acknowledge(
    id: int,
    body: AcknowledgeAlertDto,
    request: Request,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Acknowledge alert"""
    try:
        service = AlertsService(db)
        # Use the current user's UUID directly
        return service.acknowledgeAlert(id, current_user.id, current_user.tenant_id, body.notes)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error acknowledging alert {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to acknowledge alert")

@router.put("/{id}/resolve", response_model=GeneratedAlertResponse)
def resolve(
    id: int,
    body: ResolveAlertDto,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Resolve alert"""
    try:
        service = AlertsService(db)
        return service.resolveAlert(id, current_user.tenant_id, body.notes)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error resolving alert {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to resolve alert")
