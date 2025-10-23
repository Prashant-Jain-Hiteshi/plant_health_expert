import logging
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.api.deps import get_current_admin
from app.models.user import User
from app.services.treatment import TreatmentsService
from app.schemas.treatment import (
    CreateTreatmentTypeDto, UpdateTreatmentTypeDto, TreatmentTypeResponse,
    CreateTreatmentDto, UpdateTreatmentDto, TreatmentResponse, TreatmentPaginatedResponse,
    CreatePlantTreatmentDto, UpdatePlantTreatmentDto, PlantTreatmentResponse, PlantTreatmentPaginatedResponse
)
from app.utils.exceptions import (
    TaxonomyNotFoundException,
    TaxonomyValidationException
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/treatments", tags=["Treatments"])


# ==================== TREATMENT TYPE ENDPOINTS ====================

@router.post("/types", response_model=TreatmentTypeResponse, status_code=status.HTTP_201_CREATED)
def createType(
    data: CreateTreatmentTypeDto,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Create treatment type"""
    try:
        service = TreatmentsService(db)
        return service.createType(data, current_user.tenant_id)
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error creating treatment type: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to create treatment type: {str(e)}")

@router.get("/types")
def findAllTypes(
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get all treatment types"""
    try:
        service = TreatmentsService(db)
        return service.findAllTypes(current_user.tenant_id)
    except Exception as e:
        logger.error(f"❌ Error fetching treatment types: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch treatment types")

@router.get("/types/{id}", response_model=TreatmentTypeResponse)
def findTypeById(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get treatment type by ID"""
    try:
        service = TreatmentsService(db)
        return service.findTypeById(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error fetching treatment type {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch treatment type")

@router.put("/types/{id}", response_model=TreatmentTypeResponse)
def updateType(
    id: int,
    data: UpdateTreatmentTypeDto,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Update treatment type"""
    try:
        service = TreatmentsService(db)
        return service.updateType(id, data, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error updating treatment type {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update treatment type")

@router.delete("/types/{id}")
def deleteType(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Delete treatment type"""
    try:
        service = TreatmentsService(db)
        return service.deleteType(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error deleting treatment type {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to delete treatment type")


# ==================== PLANT TREATMENT ENDPOINTS (Must be before /{id} routes) ====================

@router.post("/plant-treatments", response_model=PlantTreatmentResponse, status_code=status.HTTP_201_CREATED)
def createPlantTreatment(
    data: CreatePlantTreatmentDto,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Apply treatment to plant"""
    try:
        service = TreatmentsService(db)
        return service.createPlantTreatment(data, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error creating plant treatment: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to create plant treatment: {str(e)}")

@router.get("/plant-treatments", response_model=PlantTreatmentPaginatedResponse)
def findAllPlantTreatments(
    skip: Optional[int] = Query(0, ge=0, description="Number of records to skip"),
    take: Optional[int] = Query(50, ge=1, le=10000, description="Number of records to take"),
    plantId: Optional[int] = Query(None, description="Filter by plant ID"),
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get all plant treatments"""
    try:
        service = TreatmentsService(db)
        params = {"skip": skip, "take": take, "plantId": plantId}
        return service.findAllPlantTreatments(params, current_user.tenant_id)
    except Exception as e:
        logger.error(f"❌ Error fetching plant treatments: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch plant treatments")

@router.get("/plant-treatments/{id}", response_model=PlantTreatmentResponse)
def findPlantTreatmentById(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get plant treatment by ID"""
    try:
        service = TreatmentsService(db)
        return service.findPlantTreatmentById(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error fetching plant treatment {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch plant treatment")

@router.put("/plant-treatments/{id}", response_model=PlantTreatmentResponse)
def updatePlantTreatment(
    id: int,
    data: UpdatePlantTreatmentDto,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Update plant treatment"""
    try:
        service = TreatmentsService(db)
        return service.updatePlantTreatment(id, data, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error updating plant treatment {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update plant treatment")

@router.delete("/plant-treatments/{id}")
def deletePlantTreatment(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Delete plant treatment"""
    try:
        service = TreatmentsService(db)
        return service.deletePlantTreatment(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error deleting plant treatment {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to delete plant treatment")


# ==================== TREATMENT ENDPOINTS ====================

@router.post("", response_model=TreatmentResponse, status_code=status.HTTP_201_CREATED)
def create(
    data: CreateTreatmentDto,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Create treatment"""
    try:
        service = TreatmentsService(db)
        return service.createTreatment(data, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error creating treatment: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to create treatment: {str(e)}")

@router.get("", response_model=TreatmentPaginatedResponse)
def findAll(
    skip: Optional[int] = Query(0, ge=0, description="Number of records to skip"),
    take: Optional[int] = Query(50, ge=1, le=10000, description="Number of records to take"),
    typeId: Optional[int] = Query(None, description="Filter by treatment type ID"),
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get all treatments"""
    try:
        service = TreatmentsService(db)
        params = {"skip": skip, "take": take, "typeId": typeId}
        return service.findAllTreatments(params, current_user.tenant_id)
    except Exception as e:
        logger.error(f"❌ Error fetching treatments: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch treatments")

@router.get("/{id}", response_model=TreatmentResponse)
def findOne(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get treatment by ID"""
    try:
        service = TreatmentsService(db)
        return service.findTreatmentById(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error fetching treatment {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch treatment")

@router.put("/{id}", response_model=TreatmentResponse)
def update(
    id: int,
    data: UpdateTreatmentDto,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Update treatment"""
    try:
        service = TreatmentsService(db)
        return service.updateTreatment(id, data, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error updating treatment {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update treatment")

@router.delete("/{id}")
def remove(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Delete treatment"""
    try:
        service = TreatmentsService(db)
        return service.deleteTreatment(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error deleting treatment {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to delete treatment")
