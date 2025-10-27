import logging
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.api.deps import get_current_admin
from app.models.user import User
from app.services.environmental import EnvironmentalService
from app.schemas.environmental import (
    CreateEnvironmentalFactorDto, UpdateEnvironmentalFactorDto, EnvironmentalFactorResponse,
    CreatePlantEnvironmentalRequirementDto, UpdatePlantEnvironmentalRequirementDto, 
    PlantEnvironmentalRequirementResponse,
    CreateEnvironmentalMeasurementDto, EnvironmentalMeasurementResponse,
    EnvironmentalMeasurementPaginatedResponse
)
from app.utils.exceptions import (
    TaxonomyNotFoundException,
    TaxonomyValidationException
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/environmental", tags=["Environmental"])


# ==================== ENVIRONMENTAL FACTOR ENDPOINTS ====================

@router.post("/factors", response_model=EnvironmentalFactorResponse, status_code=status.HTTP_201_CREATED)
def create_factor(
    data: CreateEnvironmentalFactorDto,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Create environmental factor"""
    try:
        service = EnvironmentalService(db)
        return service.create_factor(data, current_user.tenant_id)
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error creating environmental factor: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to create environmental factor: {str(e)}")

@router.get("/factors")
def find_all_factors(
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get all environmental factors"""
    try:
        service = EnvironmentalService(db)
        return service.find_all_factors(current_user.tenant_id)
    except Exception as e:
        logger.error(f"❌ Error fetching environmental factors: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch environmental factors")

@router.get("/factors/{id}", response_model=EnvironmentalFactorResponse)
def find_factor_by_id(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get environmental factor by ID"""
    try:
        service = EnvironmentalService(db)
        return service.find_factor_by_id(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error fetching environmental factor {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch environmental factor")

@router.put("/factors/{id}", response_model=EnvironmentalFactorResponse)
def update_factor(
    id: int,
    data: UpdateEnvironmentalFactorDto,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Update environmental factor"""
    try:
        service = EnvironmentalService(db)
        return service.update_factor(id, data, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error updating environmental factor {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update environmental factor")

@router.delete("/factors/{id}")
def delete_factor(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Delete environmental factor"""
    try:
        service = EnvironmentalService(db)
        return service.delete_factor(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error deleting environmental factor {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to delete environmental factor")


# ==================== ENVIRONMENTAL MEASUREMENT ENDPOINTS ====================

@router.post("/measurements", response_model=EnvironmentalMeasurementResponse, status_code=status.HTTP_201_CREATED)
def create_measurement(
    data: CreateEnvironmentalMeasurementDto,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Create environmental measurement"""
    try:
        service = EnvironmentalService(db)
        return service.create_measurement(data, current_user.tenant_id)
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error creating environmental measurement: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to create environmental measurement: {str(e)}")

@router.get("/measurements", response_model=EnvironmentalMeasurementPaginatedResponse)
def find_all_measurements(
    skip: Optional[int] = Query(0, ge=0, description="Number of records to skip"),
    take: Optional[int] = Query(50, ge=1, le=10000, description="Number of records to take"),
    locationId: Optional[int] = Query(None, description="Filter by location ID"),
    factorId: Optional[int] = Query(None, description="Filter by environmental factor ID"),
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get environmental measurements"""
    try:
        service = EnvironmentalService(db)
        return service.find_all_measurements(current_user.tenant_id, skip, take, locationId, factorId)
    except Exception as e:
        logger.error(f"❌ Error fetching environmental measurements: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch environmental measurements")

@router.get("/measurements/{id}", response_model=EnvironmentalMeasurementResponse)
def find_measurement_by_id(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get environmental measurement by ID"""
    try:
        service = EnvironmentalService(db)
        return service.find_measurement_by_id(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error fetching environmental measurement {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch environmental measurement")

@router.delete("/measurements/{id}")
def delete_measurement(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Delete environmental measurement"""
    try:
        service = EnvironmentalService(db)
        return service.delete_measurement(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error deleting environmental measurement {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to delete environmental measurement")


# ==================== PLANT ENVIRONMENTAL REQUIREMENT ENDPOINTS ====================

@router.post("/requirements", response_model=PlantEnvironmentalRequirementResponse, status_code=status.HTTP_201_CREATED)
def create_requirement(
    data: CreatePlantEnvironmentalRequirementDto,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Create plant environmental requirement"""
    try:
        service = EnvironmentalService(db)
        return service.create_requirement(data, current_user.tenant_id)
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error creating plant environmental requirement: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to create plant environmental requirement: {str(e)}")

@router.get("/requirements")
def find_all_requirements(
    skip: Optional[int] = Query(0, ge=0, description="Number of records to skip"),
    take: Optional[int] = Query(50, ge=1, le=10000, description="Number of records to take"),
    speciesId: Optional[int] = Query(None, description="Filter by plant species ID"),
    factorId: Optional[int] = Query(None, description="Filter by environmental factor ID"),
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get all plant environmental requirements with pagination and filtering"""
    try:
        service = EnvironmentalService(db)
        return service.find_all_requirements(current_user.tenant_id, skip, take, speciesId, factorId)
    except Exception as e:
        logger.error(f"❌ Error fetching plant environmental requirements: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch plant environmental requirements")

@router.get("/requirements/species/{speciesId}")
def find_requirements_by_species(
    speciesId: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get requirements by species"""
    try:
        service = EnvironmentalService(db)
        return service.find_requirements_by_species(speciesId, current_user.tenant_id)
    except Exception as e:
        logger.error(f"❌ Error fetching requirements for species {speciesId}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch requirements by species")

@router.get("/requirements/{id}", response_model=PlantEnvironmentalRequirementResponse)
def find_requirement_by_id(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get requirement by ID"""
    try:
        service = EnvironmentalService(db)
        return service.find_requirement_by_id(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error fetching plant environmental requirement {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch plant environmental requirement")

@router.put("/requirements/{id}", response_model=PlantEnvironmentalRequirementResponse)
def update_requirement(
    id: int,
    data: UpdatePlantEnvironmentalRequirementDto,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Update plant environmental requirement"""
    try:
        service = EnvironmentalService(db)
        return service.update_requirement(id, data, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error updating plant environmental requirement {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update plant environmental requirement")

@router.delete("/requirements/{id}")
def delete_requirement(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Delete plant environmental requirement"""
    try:
        service = EnvironmentalService(db)
        return service.delete_requirement(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error deleting plant environmental requirement {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to delete plant environmental requirement")
