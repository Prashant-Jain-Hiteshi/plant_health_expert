import logging
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.api.deps import get_current_admin
from app.models.user import User
from app.services.events import WeatherPollutionService
from app.schemas.events import (
    CreateWeatherEventDto, UpdateWeatherEventDto, WeatherEventResponse, WeatherEventPaginatedResponse,
    CreatePollutionIncidentDto, UpdatePollutionIncidentDto, PollutionIncidentResponse, PollutionIncidentPaginatedResponse,
    CreatePollutionSourceDto, UpdatePollutionSourceDto, PollutionSourceResponse,
    CreatePollutantDto, UpdatePollutantDto, PollutantResponse
)
from app.utils.exceptions import (
    TaxonomyNotFoundException,
    TaxonomyValidationException
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/events", tags=["Weather & Pollution"])


# ==================== WEATHER EVENT ENDPOINTS ====================

@router.post("/weather", response_model=WeatherEventResponse, status_code=status.HTTP_201_CREATED)
def createWeatherEvent(
    data: CreateWeatherEventDto,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Create weather event"""
    try:
        service = WeatherPollutionService(db)
        return service.createWeatherEvent(data, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error creating weather event: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to create weather event: {str(e)}")

@router.get("/weather", response_model=WeatherEventPaginatedResponse)
def findAllWeatherEvents(
    skip: Optional[int] = Query(0, ge=0, description="Number of records to skip"),
    take: Optional[int] = Query(50, ge=1, le=10000, description="Number of records to take"),
    locationId: Optional[int] = Query(None, description="Filter by location ID"),
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get all weather events"""
    try:
        service = WeatherPollutionService(db)
        params = {"skip": skip, "take": take, "locationId": locationId}
        return service.findAllWeatherEvents(params, current_user.tenant_id)
    except Exception as e:
        logger.error(f"❌ Error fetching weather events: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch weather events")

@router.get("/weather/{id}", response_model=WeatherEventResponse)
def findWeatherEventById(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get weather event by ID"""
    try:
        service = WeatherPollutionService(db)
        return service.findWeatherEventById(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error fetching weather event {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch weather event")

@router.put("/weather/{id}", response_model=WeatherEventResponse)
def updateWeatherEvent(
    id: int,
    data: UpdateWeatherEventDto,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Update weather event"""
    try:
        service = WeatherPollutionService(db)
        return service.updateWeatherEvent(id, data, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error updating weather event {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update weather event")

@router.delete("/weather/{id}")
def deleteWeatherEvent(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Delete weather event"""
    try:
        service = WeatherPollutionService(db)
        return service.deleteWeatherEvent(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error deleting weather event {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to delete weather event")


# ==================== POLLUTION INCIDENT ENDPOINTS ====================

@router.post("/pollution", response_model=PollutionIncidentResponse, status_code=status.HTTP_201_CREATED)
def createPollutionIncident(
    data: CreatePollutionIncidentDto,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Create pollution incident"""
    try:
        service = WeatherPollutionService(db)
        return service.createPollutionIncident(data, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error creating pollution incident: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to create pollution incident: {str(e)}")

@router.get("/pollution", response_model=PollutionIncidentPaginatedResponse)
def findAllPollutionIncidents(
    skip: Optional[int] = Query(0, ge=0, description="Number of records to skip"),
    take: Optional[int] = Query(50, ge=1, le=10000, description="Number of records to take"),
    locationId: Optional[int] = Query(None, description="Filter by location ID"),
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get all pollution incidents"""
    try:
        service = WeatherPollutionService(db)
        params = {"skip": skip, "take": take, "locationId": locationId}
        return service.findAllPollutionIncidents(params, current_user.tenant_id)
    except Exception as e:
        logger.error(f"❌ Error fetching pollution incidents: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch pollution incidents")

@router.get("/pollution/{id}", response_model=PollutionIncidentResponse)
def findPollutionIncidentById(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get pollution incident by ID"""
    try:
        service = WeatherPollutionService(db)
        return service.findPollutionIncidentById(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error fetching pollution incident {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch pollution incident")

@router.put("/pollution/{id}", response_model=PollutionIncidentResponse)
def updatePollutionIncident(
    id: int,
    data: UpdatePollutionIncidentDto,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Update pollution incident"""
    try:
        service = WeatherPollutionService(db)
        return service.updatePollutionIncident(id, data, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error updating pollution incident {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update pollution incident")

@router.delete("/pollution/{id}")
def deletePollutionIncident(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Delete pollution incident"""
    try:
        service = WeatherPollutionService(db)
        return service.deletePollutionIncident(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error deleting pollution incident {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to delete pollution incident")


# ==================== POLLUTION SOURCE ENDPOINTS ====================

@router.post("/pollution/sources", response_model=PollutionSourceResponse, status_code=status.HTTP_201_CREATED)
def createPollutionSource(
    data: CreatePollutionSourceDto,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Create pollution source"""
    try:
        service = WeatherPollutionService(db)
        return service.createPollutionSource(data, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error creating pollution source: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to create pollution source: {str(e)}")

@router.get("/pollution/sources/{id}", response_model=PollutionSourceResponse)
def findPollutionSourceById(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get pollution source by ID"""
    try:
        service = WeatherPollutionService(db)
        return service.findPollutionSourceById(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error fetching pollution source {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch pollution source")

@router.put("/pollution/sources/{id}", response_model=PollutionSourceResponse)
def updatePollutionSource(
    id: int,
    data: UpdatePollutionSourceDto,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Update pollution source"""
    try:
        service = WeatherPollutionService(db)
        return service.updatePollutionSource(id, data, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error updating pollution source {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update pollution source")

@router.delete("/pollution/sources/{id}")
def deletePollutionSource(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Delete pollution source"""
    try:
        service = WeatherPollutionService(db)
        return service.deletePollutionSource(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error deleting pollution source {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to delete pollution source")


# ==================== POLLUTANT ENDPOINTS ====================

@router.post("/pollution/pollutants", response_model=PollutantResponse, status_code=status.HTTP_201_CREATED)
def createPollutant(
    data: CreatePollutantDto,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Create pollutant"""
    try:
        service = WeatherPollutionService(db)
        return service.createPollutant(data, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error creating pollutant: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to create pollutant: {str(e)}")

@router.get("/pollution/pollutants/{id}", response_model=PollutantResponse)
def findPollutantById(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get pollutant by ID"""
    try:
        service = WeatherPollutionService(db)
        return service.findPollutantById(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error fetching pollutant {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch pollutant")

@router.put("/pollution/pollutants/{id}", response_model=PollutantResponse)
def updatePollutant(
    id: int,
    data: UpdatePollutantDto,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Update pollutant"""
    try:
        service = WeatherPollutionService(db)
        return service.updatePollutant(id, data, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error updating pollutant {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update pollutant")

@router.delete("/pollution/pollutants/{id}")
def deletePollutant(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Delete pollutant"""
    try:
        service = WeatherPollutionService(db)
        return service.deletePollutant(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error deleting pollutant {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to delete pollutant")
