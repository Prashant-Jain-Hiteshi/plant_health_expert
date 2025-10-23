import logging
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.api.deps import get_current_admin
from app.models.user import User
from app.services.plant_species import PlantSpeciesService
from app.services.individual_plant import IndividualPlantService
from app.schemas.plant_species import (
    PlantSpeciesCreate, 
    PlantSpeciesUpdate, 
    PlantSpeciesResponse,
    PlantSpeciesPaginatedResponse
)
from app.schemas.individual_plant import (
    IndividualPlantCreate,
    IndividualPlantUpdate,
    IndividualPlantResponse,
    IndividualPlantPaginatedResponse,
    PlantStatistics
)
from app.utils.exceptions import (
    TaxonomyNotFoundException,
    TaxonomyValidationException,
    TaxonomyHasChildrenException
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/plants", tags=["Plants"])

# ==================== PLANT SPECIES ====================

@router.post("/species", response_model=PlantSpeciesResponse, status_code=status.HTTP_201_CREATED)
def create_species(
    data: PlantSpeciesCreate,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Create new plant species"""
    try:
        service = PlantSpeciesService(db)
        return service.create_plant_species(data, current_user.tenant_id)
    except TaxonomyValidationException as e:
        logger.error(f"❌ Validation error creating plant species: {str(e)}")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error creating plant species: {str(e)}")
        import traceback
        logger.error(f"❌ Full traceback: {traceback.format_exc()}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to create plant species: {str(e)}")

@router.get("/species", response_model=PlantSpeciesPaginatedResponse)
def find_all_species(
    skip: Optional[int] = Query(0, ge=0, description="Number of records to skip"),
    take: Optional[int] = Query(50, ge=1, le=10000, description="Number of records to take"),
    search: Optional[str] = Query(None, description="Search in scientific name, common name, genus name, or family name"),
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get all plant species with pagination and search"""
    try:
        service = PlantSpeciesService(db)
        return service.find_all_plant_species(current_user.tenant_id, skip, take, search)
    except Exception as e:
        logger.error(f"❌ Error fetching plant species: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch plant species")

@router.get("/species/{id}", response_model=PlantSpeciesResponse)
def find_species_by_id(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get plant species by ID"""
    try:
        service = PlantSpeciesService(db)
        return service.find_plant_species_by_id(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error fetching plant species {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch plant species")

@router.put("/species/{id}", response_model=PlantSpeciesResponse)
def update_species(
    id: int,
    data: PlantSpeciesUpdate,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Update plant species"""
    try:
        service = PlantSpeciesService(db)
        return service.update_plant_species(id, data, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error updating plant species {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update plant species")

@router.delete("/species/{id}")
def delete_species(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Delete plant species"""
    try:
        service = PlantSpeciesService(db)
        return service.delete_plant_species(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyHasChildrenException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error deleting plant species {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to delete plant species")

# ==================== INDIVIDUAL PLANTS ====================

@router.post("/individual", response_model=IndividualPlantResponse, status_code=status.HTTP_201_CREATED)
def create_individual_plant(
    data: IndividualPlantCreate,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Create new individual plant"""
    try:
        service = IndividualPlantService(db)
        return service.create_individual_plant(data, current_user.tenant_id)
    except TaxonomyValidationException as e:
        logger.error(f"❌ Validation error creating individual plant: {str(e)}")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error creating individual plant: {str(e)}")
        import traceback
        logger.error(f"❌ Full traceback: {traceback.format_exc()}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to create individual plant: {str(e)}")

@router.get("/individual", response_model=IndividualPlantPaginatedResponse)
def find_all_individual_plants(
    skip: Optional[int] = Query(0, ge=0, description="Number of records to skip"),
    take: Optional[int] = Query(50, ge=1, le=10000, description="Number of records to take"),
    search: Optional[str] = Query(None, description="Search in plant tag, plant name, or species names"),
    speciesId: Optional[int] = Query(None, description="Filter by plant species ID"),
    locationId: Optional[int] = Query(None, description="Filter by location ID"),
    healthStatus: Optional[str] = Query(None, description="Filter by health status"),
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get all individual plants with filters"""
    try:
        service = IndividualPlantService(db)
        return service.find_all_individual_plants(
            current_user.tenant_id, skip, take, search, speciesId, locationId, healthStatus
        )
    except Exception as e:
        logger.error(f"❌ Error fetching individual plants: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch individual plants")

@router.get("/individual/{id}", response_model=IndividualPlantResponse)
def find_individual_plant_by_id(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get individual plant by ID with full history"""
    try:
        service = IndividualPlantService(db)
        return service.find_individual_plant_by_id(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error fetching individual plant {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch individual plant")

@router.put("/individual/{id}", response_model=IndividualPlantResponse)
def update_individual_plant(
    id: int,
    data: IndividualPlantUpdate,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Update individual plant"""
    try:
        service = IndividualPlantService(db)
        return service.update_individual_plant(id, data, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error updating individual plant {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update individual plant")

@router.delete("/individual/{id}")
def delete_individual_plant(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Delete individual plant"""
    try:
        service = IndividualPlantService(db)
        return service.delete_individual_plant(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error deleting individual plant {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to delete individual plant")

# ==================== STATISTICS ====================

@router.get("/stats", response_model=PlantStatistics)
def get_plant_statistics(
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get plant statistics"""
    try:
        service = IndividualPlantService(db)
        return service.get_plant_statistics(current_user.tenant_id)
    except Exception as e:
        logger.error(f"❌ Error fetching plant statistics: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch plant statistics")
