import logging
from typing import List, Dict, Any, Optional
from uuid import UUID
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.repositories.events import EventsRepository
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


class WeatherPollutionService:
    def __init__(self, db: Session):
        self.db = db
        self.repository = EventsRepository(db)

    # ==================== WEATHER EVENT METHODS ====================

    def createWeatherEvent(self, data: CreateWeatherEventDto, tenant_id: UUID) -> WeatherEventResponse:
        try:
            logger.debug(f"🌤️ Creating weather event with data: {data.model_dump()}")
            
            # Validate location exists if provided
            if data.locationId and not self.repository.location_exists(data.locationId, tenant_id):
                raise TaxonomyNotFoundException(f"Location with ID {data.locationId} not found")
            
            event_data = data.model_dump()
            
            # Handle date conversion
            if isinstance(event_data['eventDate'], str):
                event_data['eventDate'] = datetime.fromisoformat(event_data['eventDate'].replace('Z', '+00:00'))
            
            weather_event = self.repository.create_weather_event(event_data, tenant_id)
            
            logger.info(f"✅ Created weather event: {weather_event.eventType} (ID: {weather_event.id})")
            return self._build_weather_event_response(weather_event)
            
        except Exception as e:
            logger.error(f"❌ Error creating weather event: {str(e)}")
            raise

    def findAllWeatherEvents(self, params: Optional[Dict[str, Any]], tenant_id: UUID) -> WeatherEventPaginatedResponse:
        try:
            skip = params.get('skip', 0) if params else 0
            take = params.get('take', 50) if params else 50
            location_id = params.get('locationId') if params else None
            
            logger.debug(f"🔍 Fetching weather events - skip: {skip}, take: {take}, locationId: {location_id}")
            
            data, total = self.repository.get_all_weather_events(tenant_id, skip, take, location_id)
            
            event_responses = [self._build_weather_event_response(event) for event in data]
            
            page = (skip // take) + 1 if take > 0 else 1
            total_pages = (total + take - 1) // take if take > 0 else 1
            
            logger.info(f"✅ Found {len(event_responses)} weather events (total: {total})")
            
            return WeatherEventPaginatedResponse(
                data=event_responses,
                total=total,
                page=page,
                pageSize=take,
                totalPages=total_pages
            )
        except Exception as e:
            logger.error(f"❌ Error fetching weather events: {str(e)}")
            raise

    def findWeatherEventById(self, event_id: int, tenant_id: UUID) -> WeatherEventResponse:
        try:
            weather_event = self.repository.get_weather_event_by_id(event_id, tenant_id)
            if not weather_event:
                raise TaxonomyNotFoundException(f"Weather event with ID {event_id} not found")
            return self._build_weather_event_response(weather_event)
        except Exception as e:
            logger.error(f"❌ Error fetching weather event {event_id}: {str(e)}")
            raise

    def updateWeatherEvent(self, event_id: int, data: UpdateWeatherEventDto, tenant_id: UUID) -> WeatherEventResponse:
        try:
            existing_event = self.repository.get_weather_event_by_id(event_id, tenant_id)
            if not existing_event:
                raise TaxonomyNotFoundException(f"Weather event with ID {event_id} not found")
            
            # Validate location exists if being updated
            if data.locationId and not self.repository.location_exists(data.locationId, tenant_id):
                raise TaxonomyNotFoundException(f"Location with ID {data.locationId} not found")
            
            update_data = data.model_dump(exclude_unset=True)
            
            # Handle date conversion
            if update_data.get('eventDate') and isinstance(update_data['eventDate'], str):
                update_data['eventDate'] = datetime.fromisoformat(update_data['eventDate'].replace('Z', '+00:00'))
            
            weather_event = self.repository.update_weather_event(event_id, update_data, tenant_id)
            
            logger.info(f"✅ Updated weather event ID: {weather_event.id}")
            return self._build_weather_event_response(weather_event)
        except Exception as e:
            logger.error(f"❌ Error updating weather event {event_id}: {str(e)}")
            raise

    def deleteWeatherEvent(self, event_id: int, tenant_id: UUID) -> Dict[str, Any]:
        try:
            existing_event = self.repository.get_weather_event_by_id(event_id, tenant_id)
            if not existing_event:
                raise TaxonomyNotFoundException(f"Weather event with ID {event_id} not found")
            
            success = self.repository.delete_weather_event(event_id, tenant_id)
            if not success:
                raise TaxonomyNotFoundException(f"Weather event with ID {event_id} not found")
            
            logger.info(f"✅ Deleted weather event ID: {event_id}")
            return {"message": "Weather event deleted successfully"}
        except Exception as e:
            logger.error(f"❌ Error deleting weather event {event_id}: {str(e)}")
            raise

    # ==================== POLLUTION INCIDENT METHODS ====================

    def createPollutionIncident(self, data: CreatePollutionIncidentDto, tenant_id: UUID) -> PollutionIncidentResponse:
        try:
            logger.debug(f"🏭 Creating pollution incident with data: {data.model_dump()}")
            
            # Validate location exists if provided
            if data.locationId and not self.repository.location_exists(data.locationId, tenant_id):
                raise TaxonomyNotFoundException(f"Location with ID {data.locationId} not found")
            
            incident_data = data.model_dump()
            
            # Handle date conversion
            if isinstance(incident_data['incidentDate'], str):
                incident_data['incidentDate'] = datetime.fromisoformat(incident_data['incidentDate'].replace('Z', '+00:00'))
            
            if incident_data.get('resolutionDate') and isinstance(incident_data['resolutionDate'], str):
                incident_data['resolutionDate'] = datetime.fromisoformat(incident_data['resolutionDate'].replace('Z', '+00:00'))
            
            pollution_incident = self.repository.create_pollution_incident(incident_data, tenant_id)
            
            logger.info(f"✅ Created pollution incident: {pollution_incident.incidentType} (ID: {pollution_incident.id})")
            return self._build_pollution_incident_response(pollution_incident)
            
        except Exception as e:
            logger.error(f"❌ Error creating pollution incident: {str(e)}")
            raise

    def findAllPollutionIncidents(self, params: Optional[Dict[str, Any]], tenant_id: UUID) -> PollutionIncidentPaginatedResponse:
        try:
            skip = params.get('skip', 0) if params else 0
            take = params.get('take', 50) if params else 50
            location_id = params.get('locationId') if params else None
            
            logger.debug(f"🔍 Fetching pollution incidents - skip: {skip}, take: {take}, locationId: {location_id}")
            
            data, total = self.repository.get_all_pollution_incidents(tenant_id, skip, take, location_id)
            
            incident_responses = [self._build_pollution_incident_response(incident) for incident in data]
            
            page = (skip // take) + 1 if take > 0 else 1
            total_pages = (total + take - 1) // take if take > 0 else 1
            
            logger.info(f"✅ Found {len(incident_responses)} pollution incidents (total: {total})")
            
            return PollutionIncidentPaginatedResponse(
                data=incident_responses,
                total=total,
                page=page,
                pageSize=take,
                totalPages=total_pages
            )
        except Exception as e:
            logger.error(f"❌ Error fetching pollution incidents: {str(e)}")
            raise

    def findPollutionIncidentById(self, incident_id: int, tenant_id: UUID) -> PollutionIncidentResponse:
        try:
            pollution_incident = self.repository.get_pollution_incident_by_id(incident_id, tenant_id)
            if not pollution_incident:
                raise TaxonomyNotFoundException(f"Pollution incident with ID {incident_id} not found")
            return self._build_pollution_incident_response(pollution_incident, include_sources=True)
        except Exception as e:
            logger.error(f"❌ Error fetching pollution incident {incident_id}: {str(e)}")
            raise

    def updatePollutionIncident(self, incident_id: int, data: UpdatePollutionIncidentDto, tenant_id: UUID) -> PollutionIncidentResponse:
        try:
            existing_incident = self.repository.get_pollution_incident_by_id(incident_id, tenant_id)
            if not existing_incident:
                raise TaxonomyNotFoundException(f"Pollution incident with ID {incident_id} not found")
            
            # Validate location exists if being updated
            if data.locationId and not self.repository.location_exists(data.locationId, tenant_id):
                raise TaxonomyNotFoundException(f"Location with ID {data.locationId} not found")
            
            update_data = data.model_dump(exclude_unset=True)
            
            # Handle date conversion
            if update_data.get('incidentDate') and isinstance(update_data['incidentDate'], str):
                update_data['incidentDate'] = datetime.fromisoformat(update_data['incidentDate'].replace('Z', '+00:00'))
            
            if update_data.get('resolutionDate') and isinstance(update_data['resolutionDate'], str):
                update_data['resolutionDate'] = datetime.fromisoformat(update_data['resolutionDate'].replace('Z', '+00:00'))
            
            pollution_incident = self.repository.update_pollution_incident(incident_id, update_data, tenant_id)
            
            logger.info(f"✅ Updated pollution incident ID: {pollution_incident.id}")
            return self._build_pollution_incident_response(pollution_incident)
        except Exception as e:
            logger.error(f"❌ Error updating pollution incident {incident_id}: {str(e)}")
            raise

    def deletePollutionIncident(self, incident_id: int, tenant_id: UUID) -> Dict[str, Any]:
        try:
            existing_incident = self.repository.get_pollution_incident_by_id(incident_id, tenant_id)
            if not existing_incident:
                raise TaxonomyNotFoundException(f"Pollution incident with ID {incident_id} not found")
            
            success = self.repository.delete_pollution_incident(incident_id, tenant_id)
            if not success:
                raise TaxonomyNotFoundException(f"Pollution incident with ID {incident_id} not found")
            
            logger.info(f"✅ Deleted pollution incident ID: {incident_id}")
            return {"message": "Pollution incident deleted successfully"}
        except Exception as e:
            logger.error(f"❌ Error deleting pollution incident {incident_id}: {str(e)}")
            raise

    # ==================== POLLUTION SOURCE METHODS ====================

    def createPollutionSource(self, data: CreatePollutionSourceDto, tenant_id: UUID) -> PollutionSourceResponse:
        try:
            logger.debug(f"🏭 Creating pollution source with data: {data.model_dump()}")
            
            # Validate pollution incident exists
            if not self.repository.pollution_incident_exists(data.pollutionIncidentId, tenant_id):
                raise TaxonomyNotFoundException(f"Pollution incident with ID {data.pollutionIncidentId} not found")
            
            source_data = data.model_dump()
            pollution_source = self.repository.create_pollution_source(source_data, tenant_id)
            
            logger.info(f"✅ Created pollution source: {pollution_source.sourceName} (ID: {pollution_source.id})")
            return self._build_pollution_source_response(pollution_source)
            
        except Exception as e:
            logger.error(f"❌ Error creating pollution source: {str(e)}")
            raise

    def findPollutionSourceById(self, source_id: int, tenant_id: UUID) -> PollutionSourceResponse:
        try:
            pollution_source = self.repository.get_pollution_source_by_id(source_id, tenant_id)
            if not pollution_source:
                raise TaxonomyNotFoundException(f"Pollution source with ID {source_id} not found")
            return self._build_pollution_source_response(pollution_source, include_pollutants=True)
        except Exception as e:
            logger.error(f"❌ Error fetching pollution source {source_id}: {str(e)}")
            raise

    def updatePollutionSource(self, source_id: int, data: UpdatePollutionSourceDto, tenant_id: UUID) -> PollutionSourceResponse:
        try:
            existing_source = self.repository.get_pollution_source_by_id(source_id, tenant_id)
            if not existing_source:
                raise TaxonomyNotFoundException(f"Pollution source with ID {source_id} not found")
            
            update_data = data.model_dump(exclude_unset=True)
            pollution_source = self.repository.update_pollution_source(source_id, update_data, tenant_id)
            
            logger.info(f"✅ Updated pollution source ID: {pollution_source.id}")
            return self._build_pollution_source_response(pollution_source)
        except Exception as e:
            logger.error(f"❌ Error updating pollution source {source_id}: {str(e)}")
            raise

    def deletePollutionSource(self, source_id: int, tenant_id: UUID) -> Dict[str, Any]:
        try:
            existing_source = self.repository.get_pollution_source_by_id(source_id, tenant_id)
            if not existing_source:
                raise TaxonomyNotFoundException(f"Pollution source with ID {source_id} not found")
            
            success = self.repository.delete_pollution_source(source_id, tenant_id)
            if not success:
                raise TaxonomyNotFoundException(f"Pollution source with ID {source_id} not found")
            
            logger.info(f"✅ Deleted pollution source ID: {source_id}")
            return {"message": "Pollution source deleted successfully"}
        except Exception as e:
            logger.error(f"❌ Error deleting pollution source {source_id}: {str(e)}")
            raise

    # ==================== POLLUTANT METHODS ====================

    def createPollutant(self, data: CreatePollutantDto, tenant_id: UUID) -> PollutantResponse:
        try:
            logger.debug(f"☠️ Creating pollutant with data: {data.model_dump()}")
            
            # Validate pollution source exists
            if not self.repository.pollution_source_exists(data.pollutionSourceId, tenant_id):
                raise TaxonomyNotFoundException(f"Pollution source with ID {data.pollutionSourceId} not found")
            
            pollutant_data = data.model_dump()
            pollutant = self.repository.create_pollutant(pollutant_data, tenant_id)
            
            logger.info(f"✅ Created pollutant: {pollutant.pollutantName} (ID: {pollutant.id})")
            return self._build_pollutant_response(pollutant)
            
        except Exception as e:
            logger.error(f"❌ Error creating pollutant: {str(e)}")
            raise

    def findPollutantById(self, pollutant_id: int, tenant_id: UUID) -> PollutantResponse:
        try:
            pollutant = self.repository.get_pollutant_by_id(pollutant_id, tenant_id)
            if not pollutant:
                raise TaxonomyNotFoundException(f"Pollutant with ID {pollutant_id} not found")
            return self._build_pollutant_response(pollutant)
        except Exception as e:
            logger.error(f"❌ Error fetching pollutant {pollutant_id}: {str(e)}")
            raise

    def updatePollutant(self, pollutant_id: int, data: UpdatePollutantDto, tenant_id: UUID) -> PollutantResponse:
        try:
            existing_pollutant = self.repository.get_pollutant_by_id(pollutant_id, tenant_id)
            if not existing_pollutant:
                raise TaxonomyNotFoundException(f"Pollutant with ID {pollutant_id} not found")
            
            update_data = data.model_dump(exclude_unset=True)
            pollutant = self.repository.update_pollutant(pollutant_id, update_data, tenant_id)
            
            logger.info(f"✅ Updated pollutant ID: {pollutant.id}")
            return self._build_pollutant_response(pollutant)
        except Exception as e:
            logger.error(f"❌ Error updating pollutant {pollutant_id}: {str(e)}")
            raise

    def deletePollutant(self, pollutant_id: int, tenant_id: UUID) -> Dict[str, Any]:
        try:
            existing_pollutant = self.repository.get_pollutant_by_id(pollutant_id, tenant_id)
            if not existing_pollutant:
                raise TaxonomyNotFoundException(f"Pollutant with ID {pollutant_id} not found")
            
            success = self.repository.delete_pollutant(pollutant_id, tenant_id)
            if not success:
                raise TaxonomyNotFoundException(f"Pollutant with ID {pollutant_id} not found")
            
            logger.info(f"✅ Deleted pollutant ID: {pollutant_id}")
            return {"message": "Pollutant deleted successfully"}
        except Exception as e:
            logger.error(f"❌ Error deleting pollutant {pollutant_id}: {str(e)}")
            raise

    # ==================== HELPER METHODS ====================

    def _build_weather_event_response(self, weather_event) -> WeatherEventResponse:
        """Build WeatherEventResponse with relationships"""
        response_data = {
            "id": weather_event.id,
            "locationId": weather_event.locationId,
            "eventType": weather_event.eventType,
            "eventDate": weather_event.eventDate,
            "duration": weather_event.duration,
            "temperature": weather_event.temperature,
            "humidity": weather_event.humidity,
            "windSpeed": weather_event.windSpeed,
            "rainfall": weather_event.rainfall,
            "description": weather_event.description,
            "createdAt": weather_event.createdAt,
            "updatedAt": weather_event.updatedAt
        }
        
        # Add location info if available
        if hasattr(weather_event, 'location') and weather_event.location:
            response_data["location"] = {
                "id": weather_event.location.id,
                "name": weather_event.location.name,
                "latitude": weather_event.location.latitude,
                "longitude": weather_event.location.longitude
            }
        
        return WeatherEventResponse(**response_data)

    def _build_pollution_incident_response(self, pollution_incident, include_sources: bool = False) -> PollutionIncidentResponse:
        """Build PollutionIncidentResponse with relationships"""
        response_data = {
            "id": pollution_incident.id,
            "locationId": pollution_incident.locationId,
            "incidentDate": pollution_incident.incidentDate,
            "incidentType": pollution_incident.incidentType,
            "severity": pollution_incident.severity,
            "description": pollution_incident.description,
            "reportedBy": pollution_incident.reportedBy,
            "resolutionDate": pollution_incident.resolutionDate,
            "createdAt": pollution_incident.createdAt,
            "updatedAt": pollution_incident.updatedAt
        }
        
        # Add location info if available
        if hasattr(pollution_incident, 'location') and pollution_incident.location:
            response_data["location"] = {
                "id": pollution_incident.location.id,
                "name": pollution_incident.location.name,
                "latitude": pollution_incident.location.latitude,
                "longitude": pollution_incident.location.longitude
            }
        
        if include_sources and hasattr(pollution_incident, 'pollutionSources') and pollution_incident.pollutionSources:
            response_data["pollutionSources"] = [
                {
                    "id": source.id,
                    "sourceName": source.sourceName,
                    "sourceType": source.sourceType,
                    "pollutants": [
                        {
                            "id": pollutant.id,
                            "pollutantName": pollutant.pollutantName,
                            "concentration": pollutant.concentration,
                            "unit": pollutant.unit,
                            "toxicityLevel": pollutant.toxicityLevel
                        } for pollutant in source.pollutants
                    ] if source.pollutants else []
                } for source in pollution_incident.pollutionSources
            ]
        
        return PollutionIncidentResponse(**response_data)

    def _build_pollution_source_response(self, pollution_source, include_pollutants: bool = False) -> PollutionSourceResponse:
        """Build PollutionSourceResponse with relationships"""
        response_data = {
            "id": pollution_source.id,
            "pollutionIncidentId": pollution_source.pollutionIncidentId,
            "sourceName": pollution_source.sourceName,
            "sourceType": pollution_source.sourceType,
            "description": pollution_source.description,
            "createdAt": pollution_source.createdAt,
            "updatedAt": pollution_source.updatedAt
        }
        
        # Add pollution incident info if available
        if hasattr(pollution_source, 'pollutionIncident') and pollution_source.pollutionIncident:
            response_data["pollutionIncident"] = {
                "id": pollution_source.pollutionIncident.id,
                "incidentType": pollution_source.pollutionIncident.incidentType,
                "incidentDate": pollution_source.pollutionIncident.incidentDate,
                "severity": pollution_source.pollutionIncident.severity
            }
        
        if include_pollutants and hasattr(pollution_source, 'pollutants') and pollution_source.pollutants:
            response_data["pollutants"] = [
                {
                    "id": pollutant.id,
                    "pollutantName": pollutant.pollutantName,
                    "concentration": pollutant.concentration,
                    "unit": pollutant.unit,
                    "toxicityLevel": pollutant.toxicityLevel
                } for pollutant in pollution_source.pollutants
            ]
        
        return PollutionSourceResponse(**response_data)

    def _build_pollutant_response(self, pollutant) -> PollutantResponse:
        """Build PollutantResponse with relationships"""
        response_data = {
            "id": pollutant.id,
            "pollutionSourceId": pollutant.pollutionSourceId,
            "pollutantName": pollutant.pollutantName,
            "concentration": pollutant.concentration,
            "unit": pollutant.unit,
            "toxicityLevel": pollutant.toxicityLevel,
            "createdAt": pollutant.createdAt,
            "updatedAt": pollutant.updatedAt
        }
        
        # Add pollution source info if available
        if hasattr(pollutant, 'pollutionSource') and pollutant.pollutionSource:
            response_data["pollutionSource"] = {
                "id": pollutant.pollutionSource.id,
                "sourceName": pollutant.pollutionSource.sourceName,
                "sourceType": pollutant.pollutionSource.sourceType
            }
        
        return PollutantResponse(**response_data)
