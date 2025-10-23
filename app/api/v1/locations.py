import logging
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.api.deps import get_current_admin
from app.models.user import User
from app.services.location import LocationService
from app.schemas.location import (
    CreateLocationDto, UpdateLocationDto, LocationResponse,
    LocationPaginatedResponse, LocationGeographicResponse, LocationStatistics
)
from app.utils.exceptions import (
    TaxonomyNotFoundException,
    TaxonomyValidationException,
    TaxonomyHasChildrenException
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/locations", tags=["Locations"])

# ==================== BASIC CRUD ENDPOINTS ====================

@router.post("", response_model=LocationResponse, status_code=status.HTTP_201_CREATED)
def create_location(
    data: CreateLocationDto,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Create location"""
    try:
        service = LocationService(db)
        return service.create_location(data, current_user.tenant_id)
    except TaxonomyValidationException as e:
        logger.error(f"❌ Validation error creating location: {str(e)}")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error creating location: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to create location: {str(e)}")

@router.get("", response_model=LocationPaginatedResponse)
def find_all_locations(
    skip: Optional[int] = Query(0, ge=0, description="Number of records to skip"),
    take: Optional[int] = Query(50, ge=1, le=10000, description="Number of records to take"),
    search: Optional[str] = Query(None, description="Search in location names"),
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get all locations"""
    try:
        service = LocationService(db)
        return service.find_all_locations(current_user.tenant_id, skip, take, search)
    except Exception as e:
        logger.error(f"❌ Error fetching locations: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch locations")

@router.get("/{id}", response_model=LocationResponse)
def find_one_location(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get location by ID"""
    try:
        service = LocationService(db)
        return service.find_one_location(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error fetching location {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch location")

@router.put("/{id}", response_model=LocationResponse)
def update_location(
    id: int,
    data: UpdateLocationDto,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Update location"""
    try:
        service = LocationService(db)
        return service.update_location(id, data, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error updating location {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update location")

@router.delete("/{id}")
def remove_location(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Delete location"""
    try:
        service = LocationService(db)
        return service.remove_location(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyHasChildrenException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error deleting location {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to delete location")

# ==================== GEOGRAPHIC ENHANCEMENT ENDPOINTS ====================

@router.get("/by-geography", response_model=LocationGeographicResponse)
def find_by_geography(
    continentId: Optional[int] = Query(None, description="Filter by continent ID"),
    countryId: Optional[int] = Query(None, description="Filter by country ID"),
    stateId: Optional[int] = Query(None, description="Filter by state ID"),
    districtId: Optional[int] = Query(None, description="Filter by district ID"),
    cityId: Optional[int] = Query(None, description="Filter by city ID"),
    skip: Optional[int] = Query(0, ge=0, description="Number of records to skip"),
    take: Optional[int] = Query(50, ge=1, le=10000, description="Number of records to take"),
    search: Optional[str] = Query(None, description="Search in location names"),
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get locations by geographic filters"""
    try:
        filters = {
            "continentId": continentId,
            "countryId": countryId,
            "stateId": stateId,
            "districtId": districtId,
            "cityId": cityId,
            "skip": skip,
            "take": take,
            "search": search
        }
        
        service = LocationService(db)
        return service.find_by_geography(filters, current_user.tenant_id)
    except Exception as e:
        logger.error(f"❌ Error fetching locations by geography: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch locations by geography")

@router.get("/{id}/hierarchy", response_model=LocationResponse)
def find_with_hierarchy(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get location with full geographic hierarchy"""
    try:
        service = LocationService(db)
        return service.find_with_hierarchy(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error fetching location with hierarchy {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch location with hierarchy")

@router.get("/by-city/{cityId}", response_model=LocationPaginatedResponse)
def find_by_city(
    cityId: int,
    skip: Optional[int] = Query(0, ge=0, description="Number of records to skip"),
    take: Optional[int] = Query(50, ge=1, le=10000, description="Number of records to take"),
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get locations by city"""
    try:
        service = LocationService(db)
        return service.find_by_city(cityId, current_user.tenant_id, skip, take)
    except Exception as e:
        logger.error(f"❌ Error fetching locations for city {cityId}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch locations by city")

@router.get("/stats/geography", response_model=LocationStatistics)
def get_location_stats(
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get location statistics by geography"""
    try:
        service = LocationService(db)
        return service.get_location_stats(current_user.tenant_id)
    except Exception as e:
        logger.error(f"❌ Error fetching location statistics: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch location statistics")
