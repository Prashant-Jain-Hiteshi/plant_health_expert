import logging
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.api.deps import get_current_admin
from app.models.user import User
from app.services.health import HealthService
from app.schemas.health import (
    CreateHealthAssessmentDto, UpdateHealthAssessmentDto, HealthAssessmentResponse, HealthAssessmentPaginatedResponse,
    CreateObservedSymptomDto, UpdateObservedSymptomDto, ObservedSymptomResponse,
    CreatePlantDiagnosisDto, UpdatePlantDiagnosisDto, PlantDiagnosisResponse, PlantDiagnosisPaginatedResponse
)
from app.utils.exceptions import (
    TaxonomyNotFoundException,
    TaxonomyValidationException
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/health", tags=["Health"])


# ==================== HEALTH ASSESSMENT ENDPOINTS ====================

@router.post("/assessments", response_model=HealthAssessmentResponse, status_code=status.HTTP_201_CREATED)
def createAssessment(
    data: CreateHealthAssessmentDto,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Create health assessment"""
    try:
        service = HealthService(db)
        return service.createAssessment(data, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error creating health assessment: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to create health assessment: {str(e)}")

@router.get("/assessments", response_model=HealthAssessmentPaginatedResponse)
def findAllAssessments(
    skip: Optional[int] = Query(0, ge=0, description="Number of records to skip"),
    take: Optional[int] = Query(50, ge=1, le=10000, description="Number of records to take"),
    plantId: Optional[int] = Query(None, description="Filter by plant ID"),
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get all health assessments"""
    try:
        service = HealthService(db)
        params = {"skip": skip, "take": take, "plantId": plantId}
        return service.findAllAssessments(params, current_user.tenant_id)
    except Exception as e:
        logger.error(f"❌ Error fetching health assessments: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch health assessments")

@router.get("/assessments/{id}", response_model=HealthAssessmentResponse)
def findAssessmentById(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get assessment by ID"""
    try:
        service = HealthService(db)
        return service.findAssessmentById(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error fetching health assessment {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch health assessment")

@router.put("/assessments/{id}", response_model=HealthAssessmentResponse)
def updateAssessment(
    id: int,
    data: UpdateHealthAssessmentDto,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Update health assessment"""
    try:
        service = HealthService(db)
        return service.updateAssessment(id, data, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error updating health assessment {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update health assessment")

@router.delete("/assessments/{id}")
def deleteAssessment(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Delete health assessment"""
    try:
        service = HealthService(db)
        return service.deleteAssessment(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error deleting health assessment {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to delete health assessment")


# ==================== OBSERVED SYMPTOM ENDPOINTS ====================

@router.post("/observed-symptoms", response_model=ObservedSymptomResponse, status_code=status.HTTP_201_CREATED)
def createObservedSymptom(
    data: CreateObservedSymptomDto,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Add observed symptom to assessment"""
    try:
        service = HealthService(db)
        return service.createObservedSymptom(data, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error creating observed symptom: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to create observed symptom: {str(e)}")

@router.get("/observed-symptoms/{id}", response_model=ObservedSymptomResponse)
def findObservedSymptomById(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get observed symptom by ID"""
    try:
        service = HealthService(db)
        return service.findObservedSymptomById(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error fetching observed symptom {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch observed symptom")

@router.put("/observed-symptoms/{id}", response_model=ObservedSymptomResponse)
def updateObservedSymptom(
    id: int,
    data: UpdateObservedSymptomDto,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Update observed symptom"""
    try:
        service = HealthService(db)
        return service.updateObservedSymptom(id, data, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error updating observed symptom {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update observed symptom")

@router.delete("/observed-symptoms/{id}")
def deleteObservedSymptom(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Delete observed symptom"""
    try:
        service = HealthService(db)
        return service.deleteObservedSymptom(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error deleting observed symptom {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to delete observed symptom")


# ==================== PLANT DIAGNOSIS ENDPOINTS ====================

@router.post("/diagnoses", response_model=PlantDiagnosisResponse, status_code=status.HTTP_201_CREATED)
def createDiagnosis(
    data: CreatePlantDiagnosisDto,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Create plant diagnosis"""
    try:
        service = HealthService(db)
        return service.createDiagnosis(data, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error creating plant diagnosis: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to create plant diagnosis: {str(e)}")

@router.get("/diagnoses", response_model=PlantDiagnosisPaginatedResponse)
def findAllDiagnoses(
    skip: Optional[int] = Query(0, ge=0, description="Number of records to skip"),
    take: Optional[int] = Query(50, ge=1, le=10000, description="Number of records to take"),
    plantId: Optional[int] = Query(None, description="Filter by plant ID"),
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get all diagnoses"""
    try:
        service = HealthService(db)
        params = {"skip": skip, "take": take, "plantId": plantId}
        return service.findAllDiagnoses(params, current_user.tenant_id)
    except Exception as e:
        logger.error(f"❌ Error fetching plant diagnoses: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch plant diagnoses")

@router.get("/diagnoses/{id}", response_model=PlantDiagnosisResponse)
def findDiagnosisById(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get diagnosis by ID"""
    try:
        service = HealthService(db)
        return service.findDiagnosisById(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error fetching plant diagnosis {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch plant diagnosis")

@router.put("/diagnoses/{id}", response_model=PlantDiagnosisResponse)
def updateDiagnosis(
    id: int,
    data: UpdatePlantDiagnosisDto,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Update plant diagnosis"""
    try:
        service = HealthService(db)
        return service.updateDiagnosis(id, data, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error updating plant diagnosis {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update plant diagnosis")

@router.delete("/diagnoses/{id}")
def deleteDiagnosis(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Delete plant diagnosis"""
    try:
        service = HealthService(db)
        return service.deleteDiagnosis(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error deleting plant diagnosis {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to delete plant diagnosis")
