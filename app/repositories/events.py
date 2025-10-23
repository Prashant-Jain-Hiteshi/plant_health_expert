import logging
from typing import List, Optional, Tuple, Dict, Any
from uuid import UUID
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import and_, or_, func, desc
from sqlalchemy.exc import IntegrityError

from app.models.weather_event import WeatherEvent
from app.models.pollution_incident import PollutionIncident
from app.models.pollution_source import PollutionSource
from app.models.pollutant import Pollutant
from app.models.location import Location

logger = logging.getLogger(__name__)


class EventsRepository:
    def __init__(self, db: Session):
        self.db = db

    # ==================== WEATHER EVENT METHODS ====================

    def create_weather_event(self, event_data: Dict[str, Any], tenant_id: UUID) -> WeatherEvent:
        """Create a new weather event"""
        event_data["tenant_id"] = str(tenant_id)
        weather_event = WeatherEvent(**event_data)
        self.db.add(weather_event)
        self.db.commit()
        self.db.refresh(weather_event)
        return weather_event

    def get_all_weather_events(
        self, 
        tenant_id: UUID, 
        skip: int = 0, 
        take: int = 50,
        location_id: Optional[int] = None
    ) -> Tuple[List[WeatherEvent], int]:
        """Get all weather events with filtering and pagination"""
        query = self.db.query(WeatherEvent).filter(
            WeatherEvent.tenant_id == str(tenant_id)
        )
        
        # Apply location filter
        if location_id:
            query = query.filter(WeatherEvent.locationId == location_id)
        
        # Get total count
        total = query.count()
        
        # Apply pagination and ordering
        data = query.options(
            joinedload(WeatherEvent.location)
        ).order_by(desc(WeatherEvent.eventDate)).offset(skip).limit(take).all()
        
        return data, total

    def get_weather_event_by_id(self, event_id: int, tenant_id: UUID) -> Optional[WeatherEvent]:
        """Get weather event by ID with relationships"""
        return self.db.query(WeatherEvent).filter(
            and_(
                WeatherEvent.id == event_id,
                WeatherEvent.tenant_id == str(tenant_id)
            )
        ).options(
            joinedload(WeatherEvent.location)
        ).first()

    def update_weather_event(self, event_id: int, update_data: Dict[str, Any], tenant_id: UUID) -> WeatherEvent:
        """Update weather event"""
        weather_event = self.get_weather_event_by_id(event_id, tenant_id)
        if weather_event:
            for key, value in update_data.items():
                setattr(weather_event, key, value)
            self.db.commit()
            self.db.refresh(weather_event)
        return weather_event

    def delete_weather_event(self, event_id: int, tenant_id: UUID) -> bool:
        """Delete weather event"""
        weather_event = self.get_weather_event_by_id(event_id, tenant_id)
        if weather_event:
            self.db.delete(weather_event)
            self.db.commit()
            return True
        return False

    # ==================== POLLUTION INCIDENT METHODS ====================

    def create_pollution_incident(self, incident_data: Dict[str, Any], tenant_id: UUID) -> PollutionIncident:
        """Create a new pollution incident"""
        incident_data["tenant_id"] = str(tenant_id)
        pollution_incident = PollutionIncident(**incident_data)
        self.db.add(pollution_incident)
        self.db.commit()
        self.db.refresh(pollution_incident)
        return pollution_incident

    def get_all_pollution_incidents(
        self, 
        tenant_id: UUID, 
        skip: int = 0, 
        take: int = 50,
        location_id: Optional[int] = None
    ) -> Tuple[List[PollutionIncident], int]:
        """Get all pollution incidents with filtering and pagination"""
        query = self.db.query(PollutionIncident).filter(
            PollutionIncident.tenant_id == str(tenant_id)
        )
        
        # Apply location filter
        if location_id:
            query = query.filter(PollutionIncident.locationId == location_id)
        
        # Get total count
        total = query.count()
        
        # Apply pagination and ordering
        data = query.options(
            joinedload(PollutionIncident.location),
            joinedload(PollutionIncident.pollutionSources).joinedload(PollutionSource.pollutants)
        ).order_by(desc(PollutionIncident.incidentDate)).offset(skip).limit(take).all()
        
        return data, total

    def get_pollution_incident_by_id(self, incident_id: int, tenant_id: UUID) -> Optional[PollutionIncident]:
        """Get pollution incident by ID with full relationships"""
        return self.db.query(PollutionIncident).filter(
            and_(
                PollutionIncident.id == incident_id,
                PollutionIncident.tenant_id == str(tenant_id)
            )
        ).options(
            joinedload(PollutionIncident.location),
            joinedload(PollutionIncident.pollutionSources).joinedload(PollutionSource.pollutants)
        ).first()

    def update_pollution_incident(self, incident_id: int, update_data: Dict[str, Any], tenant_id: UUID) -> PollutionIncident:
        """Update pollution incident"""
        pollution_incident = self.get_pollution_incident_by_id(incident_id, tenant_id)
        if pollution_incident:
            for key, value in update_data.items():
                setattr(pollution_incident, key, value)
            self.db.commit()
            self.db.refresh(pollution_incident)
        return pollution_incident

    def delete_pollution_incident(self, incident_id: int, tenant_id: UUID) -> bool:
        """Delete pollution incident"""
        pollution_incident = self.get_pollution_incident_by_id(incident_id, tenant_id)
        if pollution_incident:
            self.db.delete(pollution_incident)
            self.db.commit()
            return True
        return False

    # ==================== POLLUTION SOURCE METHODS ====================

    def create_pollution_source(self, source_data: Dict[str, Any], tenant_id: UUID) -> PollutionSource:
        """Create a new pollution source"""
        source_data["tenant_id"] = str(tenant_id)
        pollution_source = PollutionSource(**source_data)
        self.db.add(pollution_source)
        self.db.commit()
        self.db.refresh(pollution_source)
        return pollution_source

    def get_pollution_source_by_id(self, source_id: int, tenant_id: UUID) -> Optional[PollutionSource]:
        """Get pollution source by ID with relationships"""
        return self.db.query(PollutionSource).filter(
            and_(
                PollutionSource.id == source_id,
                PollutionSource.tenant_id == str(tenant_id)
            )
        ).options(
            joinedload(PollutionSource.pollutionIncident),
            joinedload(PollutionSource.pollutants)
        ).first()

    def update_pollution_source(self, source_id: int, update_data: Dict[str, Any], tenant_id: UUID) -> PollutionSource:
        """Update pollution source"""
        pollution_source = self.get_pollution_source_by_id(source_id, tenant_id)
        if pollution_source:
            for key, value in update_data.items():
                setattr(pollution_source, key, value)
            self.db.commit()
            self.db.refresh(pollution_source)
        return pollution_source

    def delete_pollution_source(self, source_id: int, tenant_id: UUID) -> bool:
        """Delete pollution source"""
        pollution_source = self.get_pollution_source_by_id(source_id, tenant_id)
        if pollution_source:
            self.db.delete(pollution_source)
            self.db.commit()
            return True
        return False

    # ==================== POLLUTANT METHODS ====================

    def create_pollutant(self, pollutant_data: Dict[str, Any], tenant_id: UUID) -> Pollutant:
        """Create a new pollutant"""
        pollutant_data["tenant_id"] = str(tenant_id)
        pollutant = Pollutant(**pollutant_data)
        self.db.add(pollutant)
        self.db.commit()
        self.db.refresh(pollutant)
        return pollutant

    def get_pollutant_by_id(self, pollutant_id: int, tenant_id: UUID) -> Optional[Pollutant]:
        """Get pollutant by ID with relationships"""
        return self.db.query(Pollutant).filter(
            and_(
                Pollutant.id == pollutant_id,
                Pollutant.tenant_id == str(tenant_id)
            )
        ).options(
            joinedload(Pollutant.pollutionSource)
        ).first()

    def update_pollutant(self, pollutant_id: int, update_data: Dict[str, Any], tenant_id: UUID) -> Pollutant:
        """Update pollutant"""
        pollutant = self.get_pollutant_by_id(pollutant_id, tenant_id)
        if pollutant:
            for key, value in update_data.items():
                setattr(pollutant, key, value)
            self.db.commit()
            self.db.refresh(pollutant)
        return pollutant

    def delete_pollutant(self, pollutant_id: int, tenant_id: UUID) -> bool:
        """Delete pollutant"""
        pollutant = self.get_pollutant_by_id(pollutant_id, tenant_id)
        if pollutant:
            self.db.delete(pollutant)
            self.db.commit()
            return True
        return False

    # ==================== VALIDATION METHODS ====================

    def location_exists(self, location_id: int, tenant_id: UUID) -> bool:
        """Check if location exists"""
        return self.db.query(Location).filter(
            and_(
                Location.id == location_id,
                Location.tenant_id == str(tenant_id)
            )
        ).first() is not None

    def pollution_incident_exists(self, incident_id: int, tenant_id: UUID) -> bool:
        """Check if pollution incident exists"""
        return self.db.query(PollutionIncident).filter(
            and_(
                PollutionIncident.id == incident_id,
                PollutionIncident.tenant_id == str(tenant_id)
            )
        ).first() is not None

    def pollution_source_exists(self, source_id: int, tenant_id: UUID) -> bool:
        """Check if pollution source exists"""
        return self.db.query(PollutionSource).filter(
            and_(
                PollutionSource.id == source_id,
                PollutionSource.tenant_id == str(tenant_id)
            )
        ).first() is not None

    # ==================== HELPER METHODS ====================

    def get_location_environmental_summary(self, location_id: int, tenant_id: UUID) -> Dict[str, Any]:
        """Get environmental summary for a location"""
        location = self.db.query(Location).filter(
            and_(
                Location.id == location_id,
                Location.tenant_id == str(tenant_id)
            )
        ).first()
        
        if not location:
            return None
        
        weather_events = self.db.query(WeatherEvent).filter(
            and_(
                WeatherEvent.locationId == location_id,
                WeatherEvent.tenant_id == str(tenant_id)
            )
        ).order_by(desc(WeatherEvent.eventDate)).limit(10).all()
        
        pollution_incidents = self.db.query(PollutionIncident).filter(
            and_(
                PollutionIncident.locationId == location_id,
                PollutionIncident.tenant_id == str(tenant_id)
            )
        ).order_by(desc(PollutionIncident.incidentDate)).limit(10).all()
        
        return {
            "location": location,
            "weatherEvents": weather_events,
            "pollutionIncidents": pollution_incidents
        }

    def get_severe_pollution_incidents_count(self, location_id: int, tenant_id: UUID) -> int:
        """Get count of severe pollution incidents for a location"""
        return self.db.query(func.count(PollutionIncident.id)).filter(
            and_(
                PollutionIncident.locationId == location_id,
                PollutionIncident.tenant_id == str(tenant_id),
                PollutionIncident.severity.in_(['High', 'Severe', 'Critical'])
            )
        ).scalar() or 0

    def get_recent_environmental_events(self, location_id: int, tenant_id: UUID, limit: int = 5) -> List[Dict[str, Any]]:
        """Get recent environmental events (weather + pollution) for a location"""
        # Get recent weather events
        weather_events = self.db.query(WeatherEvent).filter(
            and_(
                WeatherEvent.locationId == location_id,
                WeatherEvent.tenant_id == str(tenant_id)
            )
        ).order_by(desc(WeatherEvent.eventDate)).limit(limit).all()
        
        # Get recent pollution incidents
        pollution_incidents = self.db.query(PollutionIncident).filter(
            and_(
                PollutionIncident.locationId == location_id,
                PollutionIncident.tenant_id == str(tenant_id)
            )
        ).order_by(desc(PollutionIncident.incidentDate)).limit(limit).all()
        
        # Combine and format events
        events = []
        
        for event in weather_events:
            events.append({
                "type": "weather",
                "id": event.id,
                "eventType": event.eventType,
                "date": event.eventDate,
                "description": event.description
            })
        
        for incident in pollution_incidents:
            events.append({
                "type": "pollution",
                "id": incident.id,
                "incidentType": incident.incidentType,
                "date": incident.incidentDate,
                "severity": incident.severity,
                "description": incident.description
            })
        
        # Sort by date and return top events
        events.sort(key=lambda x: x["date"], reverse=True)
        return events[:limit]
