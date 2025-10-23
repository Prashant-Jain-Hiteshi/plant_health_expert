from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from decimal import Decimal


# ==================== WEATHER EVENT SCHEMAS ====================

class WeatherEventBase(BaseModel):
    locationId: Optional[int] = None
    eventType: str = Field(..., min_length=1, max_length=100)
    eventDate: datetime
    duration: Optional[int] = Field(None, description="Duration in minutes")
    temperature: Optional[Decimal] = Field(None, description="Temperature in Celsius")
    humidity: Optional[Decimal] = Field(None, description="Humidity percentage")
    windSpeed: Optional[Decimal] = Field(None, description="Wind speed in km/h")
    rainfall: Optional[Decimal] = Field(None, description="Rainfall in mm")
    description: Optional[str] = Field(None, max_length=2000)

class CreateWeatherEventDto(WeatherEventBase):
    eventDate: str = Field(..., description="Event date in ISO format")

class UpdateWeatherEventDto(BaseModel):
    locationId: Optional[int] = None
    eventType: Optional[str] = Field(None, min_length=1, max_length=100)
    eventDate: Optional[str] = Field(None, description="Event date in ISO format")
    duration: Optional[int] = Field(None, description="Duration in minutes")
    temperature: Optional[Decimal] = Field(None, description="Temperature in Celsius")
    humidity: Optional[Decimal] = Field(None, description="Humidity percentage")
    windSpeed: Optional[Decimal] = Field(None, description="Wind speed in km/h")
    rainfall: Optional[Decimal] = Field(None, description="Rainfall in mm")
    description: Optional[str] = Field(None, max_length=2000)

class WeatherEventResponse(BaseModel):
    id: int
    locationId: Optional[int] = None
    eventType: str
    eventDate: datetime
    duration: Optional[int] = None
    temperature: Optional[Decimal] = None
    humidity: Optional[Decimal] = None
    windSpeed: Optional[Decimal] = None
    rainfall: Optional[Decimal] = None
    description: Optional[str] = None
    createdAt: datetime
    updatedAt: datetime
    location: Optional[dict] = None  # Will contain basic location info
    
    class Config:
        from_attributes = True


# ==================== POLLUTION INCIDENT SCHEMAS ====================

class PollutionIncidentBase(BaseModel):
    locationId: Optional[int] = None
    incidentDate: datetime
    incidentType: str = Field(..., min_length=1, max_length=100)
    severity: Optional[str] = Field(None, max_length=50)
    description: Optional[str] = Field(None, max_length=2000)
    reportedBy: Optional[str] = Field(None, max_length=200)
    resolutionDate: Optional[datetime] = None

class CreatePollutionIncidentDto(PollutionIncidentBase):
    incidentDate: str = Field(..., description="Incident date in ISO format")
    resolutionDate: Optional[str] = Field(None, description="Resolution date in ISO format")

class UpdatePollutionIncidentDto(BaseModel):
    locationId: Optional[int] = None
    incidentDate: Optional[str] = Field(None, description="Incident date in ISO format")
    incidentType: Optional[str] = Field(None, min_length=1, max_length=100)
    severity: Optional[str] = Field(None, max_length=50)
    description: Optional[str] = Field(None, max_length=2000)
    reportedBy: Optional[str] = Field(None, max_length=200)
    resolutionDate: Optional[str] = Field(None, description="Resolution date in ISO format")

class PollutionIncidentResponse(BaseModel):
    id: int
    locationId: Optional[int] = None
    incidentDate: datetime
    incidentType: str
    severity: Optional[str] = None
    description: Optional[str] = None
    reportedBy: Optional[str] = None
    resolutionDate: Optional[datetime] = None
    createdAt: datetime
    updatedAt: datetime
    location: Optional[dict] = None  # Will contain basic location info
    pollutionSources: Optional[List[dict]] = None  # Will be populated when needed
    
    class Config:
        from_attributes = True


# ==================== POLLUTION SOURCE SCHEMAS ====================

class PollutionSourceBase(BaseModel):
    pollutionIncidentId: int
    sourceName: str = Field(..., min_length=1, max_length=200)
    sourceType: Optional[str] = Field(None, max_length=100)
    description: Optional[str] = Field(None, max_length=2000)

class CreatePollutionSourceDto(PollutionSourceBase):
    pass

class UpdatePollutionSourceDto(BaseModel):
    sourceName: Optional[str] = Field(None, min_length=1, max_length=200)
    sourceType: Optional[str] = Field(None, max_length=100)
    description: Optional[str] = Field(None, max_length=2000)

class PollutionSourceResponse(PollutionSourceBase):
    id: int
    createdAt: datetime
    updatedAt: datetime
    pollutionIncident: Optional[dict] = None  # Will contain basic incident info
    pollutants: Optional[List[dict]] = None  # Will be populated when needed
    
    class Config:
        from_attributes = True


# ==================== POLLUTANT SCHEMAS ====================

class PollutantBase(BaseModel):
    pollutionSourceId: int
    pollutantName: str = Field(..., min_length=1, max_length=200)
    concentration: Optional[Decimal] = Field(None, description="Concentration value")
    unit: Optional[str] = Field(None, max_length=50, description="Unit of measurement")
    toxicityLevel: Optional[str] = Field(None, max_length=50)

class CreatePollutantDto(PollutantBase):
    pass

class UpdatePollutantDto(BaseModel):
    pollutantName: Optional[str] = Field(None, min_length=1, max_length=200)
    concentration: Optional[Decimal] = Field(None, description="Concentration value")
    unit: Optional[str] = Field(None, max_length=50, description="Unit of measurement")
    toxicityLevel: Optional[str] = Field(None, max_length=50)

class PollutantResponse(PollutantBase):
    id: int
    createdAt: datetime
    updatedAt: datetime
    pollutionSource: Optional[dict] = None  # Will contain basic source info
    
    class Config:
        from_attributes = True


# ==================== PAGINATED RESPONSES ====================

class WeatherEventPaginatedResponse(BaseModel):
    data: List[WeatherEventResponse]
    total: int
    page: int
    pageSize: int
    totalPages: int

class PollutionIncidentPaginatedResponse(BaseModel):
    data: List[PollutionIncidentResponse]
    total: int
    page: int
    pageSize: int
    totalPages: int


# ==================== SPECIALIZED RESPONSE SCHEMAS ====================

class WeatherEventWithLocationResponse(WeatherEventResponse):
    location: Optional[dict] = None

class PollutionIncidentWithDetailsResponse(PollutionIncidentResponse):
    pollutionSources: List[PollutionSourceResponse] = []

class PollutionSourceWithPollutantsResponse(PollutionSourceResponse):
    pollutants: List[PollutantResponse] = []

class LocationWeatherSummaryResponse(BaseModel):
    locationId: int
    locationName: str
    weatherEvents: List[WeatherEventResponse] = []
    pollutionIncidents: List[PollutionIncidentResponse] = []
    
    class Config:
        from_attributes = True

class EnvironmentalImpactResponse(BaseModel):
    locationId: int
    locationName: str
    totalWeatherEvents: int
    totalPollutionIncidents: int
    severePollutionIncidents: int
    recentEvents: List[dict] = []  # Mix of weather and pollution events
    
    class Config:
        from_attributes = True
