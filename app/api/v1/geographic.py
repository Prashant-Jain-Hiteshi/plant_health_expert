import logging
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.api.deps import get_current_admin
from app.models.user import User
from app.services.geographic import GeographicService
from app.schemas.geographic import (
    CreateContinentDto, UpdateContinentDto, ContinentResponse,
    CreateCountryDto, UpdateCountryDto, CountryResponse, CountryPaginatedResponse,
    CreateStateDto, UpdateStateDto, StateProvinceResponse, StateProvincePaginatedResponse,
    CreateDistrictDto, UpdateDistrictDto, DistrictResponse, DistrictPaginatedResponse,
    CreateCityDto, UpdateCityDto, CityResponse, CityPaginatedResponse,
    HierarchyPathResponse
)
from app.schemas.location import LocationResponse
from app.utils.exceptions import (
    TaxonomyNotFoundException,
    TaxonomyValidationException,
    TaxonomyHasChildrenException
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/geographic", tags=["Geographic"])

# ==================== CONTINENT ENDPOINTS ====================

@router.post("/continents", response_model=ContinentResponse, status_code=status.HTTP_201_CREATED)
def create_continent(
    data: CreateContinentDto,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Create continent"""
    try:
        service = GeographicService(db)
        return service.create_continent(data, current_user.tenant_id)
    except TaxonomyValidationException as e:
        logger.error(f"❌ Validation error creating continent: {str(e)}")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error creating continent: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to create continent: {str(e)}")

@router.get("/continents")
def find_all_continents(
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get all continents"""
    try:
        service = GeographicService(db)
        return service.find_all_continents(current_user.tenant_id)
    except Exception as e:
        logger.error(f"❌ Error fetching continents: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch continents")

@router.get("/continents/{id}", response_model=ContinentResponse)
def find_one_continent(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get continent by ID"""
    try:
        service = GeographicService(db)
        return service.find_one_continent(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error fetching continent {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch continent")

@router.put("/continents/{id}", response_model=ContinentResponse)
def update_continent(
    id: int,
    data: UpdateContinentDto,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Update continent"""
    try:
        service = GeographicService(db)
        return service.update_continent(id, data, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error updating continent {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update continent")

@router.delete("/continents/{id}")
def remove_continent(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Delete continent"""
    try:
        service = GeographicService(db)
        return service.remove_continent(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyHasChildrenException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error deleting continent {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to delete continent")

# ==================== COUNTRY ENDPOINTS ====================

@router.post("/countries", response_model=CountryResponse, status_code=status.HTTP_201_CREATED)
def create_country(
    data: CreateCountryDto,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Create country"""
    try:
        service = GeographicService(db)
        return service.create_country(data, current_user.tenant_id)
    except TaxonomyValidationException as e:
        logger.error(f"❌ Validation error creating country: {str(e)}")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error creating country: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to create country: {str(e)}")

@router.get("/countries", response_model=CountryPaginatedResponse)
def find_countries(
    continentId: Optional[int] = Query(None, description="Filter by continent ID"),
    skip: Optional[int] = Query(0, ge=0, description="Number of records to skip"),
    take: Optional[int] = Query(50, ge=1, le=10000, description="Number of records to take"),
    search: Optional[str] = Query(None, description="Search in country names"),
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get all countries or by continent"""
    try:
        service = GeographicService(db)
        if continentId:
            countries = service.find_countries_by_continent(continentId, current_user.tenant_id)
            return CountryPaginatedResponse(
                data=countries,
                total=len(countries),
                page=1,
                pageSize=len(countries),
                totalPages=1
            )
        return service.find_all_countries(current_user.tenant_id, skip, take, search)
    except Exception as e:
        logger.error(f"❌ Error fetching countries: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch countries")

@router.get("/countries/{id}", response_model=CountryResponse)
def find_one_country(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get country by ID"""
    try:
        service = GeographicService(db)
        return service.find_one_country(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error fetching country {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch country")

@router.put("/countries/{id}", response_model=CountryResponse)
def update_country(
    id: int,
    data: UpdateCountryDto,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Update country"""
    try:
        service = GeographicService(db)
        return service.update_country(id, data, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error updating country {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update country")

@router.delete("/countries/{id}")
def remove_country(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Delete country"""
    try:
        service = GeographicService(db)
        return service.remove_country(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyHasChildrenException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error deleting country {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to delete country")

# ==================== STATE ENDPOINTS ====================

@router.post("/states", response_model=StateProvinceResponse, status_code=status.HTTP_201_CREATED)
def create_state(
    data: CreateStateDto,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Create state/province"""
    try:
        service = GeographicService(db)
        return service.create_state(data, current_user.tenant_id)
    except TaxonomyValidationException as e:
        logger.error(f"❌ Validation error creating state: {str(e)}")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error creating state: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to create state: {str(e)}")

@router.get("/states", response_model=StateProvincePaginatedResponse)
def find_states(
    countryId: Optional[int] = Query(None, description="Filter by country ID"),
    skip: Optional[int] = Query(0, ge=0, description="Number of records to skip"),
    take: Optional[int] = Query(50, ge=1, le=10000, description="Number of records to take"),
    search: Optional[str] = Query(None, description="Search in state names"),
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get all states or by country"""
    try:
        service = GeographicService(db)
        if countryId:
            states = service.find_states_by_country(countryId, current_user.tenant_id)
            return StateProvincePaginatedResponse(
                data=states,
                total=len(states),
                page=1,
                pageSize=len(states),
                totalPages=1
            )
        return service.find_all_states(current_user.tenant_id, skip, take, search)
    except Exception as e:
        logger.error(f"❌ Error fetching states: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch states")

@router.get("/states/{id}", response_model=StateProvinceResponse)
def find_one_state(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get state/province by ID"""
    try:
        service = GeographicService(db)
        return service.find_one_state(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error fetching state {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch state")

@router.put("/states/{id}", response_model=StateProvinceResponse)
def update_state(
    id: int,
    data: UpdateStateDto,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Update state/province"""
    try:
        service = GeographicService(db)
        return service.update_state(id, data, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error updating state {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update state")

@router.delete("/states/{id}")
def remove_state(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Delete state/province"""
    try:
        service = GeographicService(db)
        return service.remove_state(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyHasChildrenException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error deleting state {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to delete state")

# ==================== DISTRICT ENDPOINTS ====================

@router.post("/districts", response_model=DistrictResponse, status_code=status.HTTP_201_CREATED)
def create_district(
    data: CreateDistrictDto,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Create district"""
    try:
        service = GeographicService(db)
        return service.create_district(data, current_user.tenant_id)
    except TaxonomyValidationException as e:
        logger.error(f"❌ Validation error creating district: {str(e)}")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error creating district: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to create district: {str(e)}")

@router.get("/districts", response_model=DistrictPaginatedResponse)
def find_districts(
    stateId: Optional[int] = Query(None, description="Filter by state ID"),
    skip: Optional[int] = Query(0, ge=0, description="Number of records to skip"),
    take: Optional[int] = Query(50, ge=1, le=10000, description="Number of records to take"),
    search: Optional[str] = Query(None, description="Search in district names"),
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get all districts or by state"""
    try:
        service = GeographicService(db)
        if stateId:
            districts = service.find_districts_by_state(stateId, current_user.tenant_id)
            return DistrictPaginatedResponse(
                data=districts,
                total=len(districts),
                page=1,
                pageSize=len(districts),
                totalPages=1
            )
        return service.find_all_districts(current_user.tenant_id, skip, take, search)
    except Exception as e:
        logger.error(f"❌ Error fetching districts: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch districts")

@router.get("/districts/{id}", response_model=DistrictResponse)
def find_one_district(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get district by ID"""
    try:
        service = GeographicService(db)
        return service.find_one_district(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error fetching district {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch district")

@router.put("/districts/{id}", response_model=DistrictResponse)
def update_district(
    id: int,
    data: UpdateDistrictDto,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Update district"""
    try:
        service = GeographicService(db)
        return service.update_district(id, data, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error updating district {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update district")

@router.delete("/districts/{id}")
def remove_district(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Delete district"""
    try:
        service = GeographicService(db)
        return service.remove_district(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyHasChildrenException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error deleting district {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to delete district")

# ==================== CITY ENDPOINTS ====================

@router.post("/cities", response_model=CityResponse, status_code=status.HTTP_201_CREATED)
def create_city(
    data: CreateCityDto,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Create city"""
    try:
        service = GeographicService(db)
        return service.create_city(data, current_user.tenant_id)
    except TaxonomyValidationException as e:
        logger.error(f"❌ Validation error creating city: {str(e)}")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error creating city: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to create city: {str(e)}")

@router.get("/cities", response_model=CityPaginatedResponse)
def find_cities(
    districtId: Optional[int] = Query(None, description="Filter by district ID"),
    skip: Optional[int] = Query(0, ge=0, description="Number of records to skip"),
    take: Optional[int] = Query(50, ge=1, le=10000, description="Number of records to take"),
    search: Optional[str] = Query(None, description="Search in city names"),
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get all cities or by district"""
    try:
        service = GeographicService(db)
        if districtId:
            cities = service.find_cities_by_district(districtId, current_user.tenant_id)
            return CityPaginatedResponse(
                data=cities,
                total=len(cities),
                page=1,
                pageSize=len(cities),
                totalPages=1
            )
        return service.find_all_cities(current_user.tenant_id, skip, take, search)
    except Exception as e:
        logger.error(f"❌ Error fetching cities: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch cities")

@router.get("/cities/{id}", response_model=CityResponse)
def find_one_city(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get city by ID"""
    try:
        service = GeographicService(db)
        return service.find_one_city(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error fetching city {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch city")

@router.put("/cities/{id}", response_model=CityResponse)
def update_city(
    id: int,
    data: UpdateCityDto,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Update city"""
    try:
        service = GeographicService(db)
        return service.update_city(id, data, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error updating city {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update city")

@router.delete("/cities/{id}")
def remove_city(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Delete city"""
    try:
        service = GeographicService(db)
        return service.remove_city(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyHasChildrenException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error deleting city {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to delete city")

# ==================== HIERARCHY ENDPOINTS ====================

@router.get("/hierarchy/city/{cityId}", response_model=HierarchyPathResponse)
def get_hierarchy_path(
    cityId: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get hierarchy path for city"""
    try:
        service = GeographicService(db)
        hierarchy = service.get_hierarchy_path(cityId, current_user.tenant_id)
        if not hierarchy:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"City with ID {cityId} not found")
        return hierarchy
    except Exception as e:
        logger.error(f"❌ Error fetching hierarchy for city {cityId}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch hierarchy")

@router.get("/hierarchy/location/{locationId}", response_model=LocationResponse)
def get_location_hierarchy_path(
    locationId: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get full hierarchy for location"""
    try:
        from app.services.location import LocationService
        service = LocationService(db)
        location = service.find_with_hierarchy(locationId, current_user.tenant_id)
        if not location:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Location with ID {locationId} not found")
        return location
    except Exception as e:
        logger.error(f"❌ Error fetching hierarchy for location {locationId}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch location hierarchy")
