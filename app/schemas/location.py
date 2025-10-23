from pydantic import BaseModel, Field, validator
from typing import Optional, List
from datetime import datetime

# ==================== LOCATION SCHEMAS ====================

class LocationBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    latitude: Optional[float] = Field(None, ge=-90, le=90)
    longitude: Optional[float] = Field(None, ge=-180, le=180)
    altitude: Optional[float] = None
    cityId: Optional[int] = None

class CreateLocationDto(LocationBase):
    pass

class UpdateLocationDto(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    latitude: Optional[float] = Field(None, ge=-90, le=90)
    longitude: Optional[float] = Field(None, ge=-180, le=180)
    altitude: Optional[float] = None
    cityId: Optional[int] = None

# Count schema for _count fields (placeholder for future relationships)
class LocationCount(BaseModel):
    plants: int = 0
    environmentalMeasurements: int = 0
    weatherEvents: int = 0
    pollutionIncidents: int = 0

class LocationResponse(LocationBase):
    id: int
    createdAt: datetime
    updatedAt: datetime
    city: Optional[dict] = None
    _count: Optional[LocationCount] = None

    class Config:
        from_attributes = True

# Paginated response schema (matches NestJS format exactly)
class LocationPaginatedResponse(BaseModel):
    data: List[LocationResponse]
    total: int
    page: int
    pageSize: int
    totalPages: int

    class Config:
        from_attributes = True

# Geographic filtering response
class LocationGeographicResponse(BaseModel):
    data: List[LocationResponse]
    total: int
    page: int
    pageSize: int
    totalPages: int

    class Config:
        from_attributes = True

# Location statistics response
class LocationStatistics(BaseModel):
    totalLocations: int
    locationsWithGeography: int
    locationsWithoutGeography: int
    locationsByCity: List[dict]

    class Config:
        from_attributes = True

# Forward reference updates will be handled in __init__.py
