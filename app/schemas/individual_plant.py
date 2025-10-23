from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum

# Import related schemas
from app.schemas.plant_species import PlantSpeciesResponse
from app.schemas.location import LocationResponse

# HealthStatus enum for validation
class HealthStatus(str, Enum):
    HEALTHY = "HEALTHY"
    STRESSED = "STRESSED"
    DISEASED = "DISEASED"
    CRITICAL = "CRITICAL"
    DEAD = "DEAD"
    RECOVERING = "RECOVERING"

# Base schemas for common fields
class IndividualPlantBase(BaseModel):
    plantSpeciesId: int = Field(..., description="ID of the plant species")
    locationId: Optional[int] = Field(None, description="ID of the location (optional)")
    plantTag: str = Field(..., min_length=1, max_length=255, description="Unique plant tag")
    plantName: Optional[str] = Field(None, max_length=255, description="Optional plant name")
    plantingDate: Optional[datetime] = Field(None, description="Date when plant was planted")
    acquisitionSource: Optional[str] = Field(None, max_length=255, description="Source of acquisition")
    healthStatus: Optional[HealthStatus] = Field(HealthStatus.HEALTHY, description="Current health status")
    notes: Optional[str] = Field(None, description="Additional notes")

class IndividualPlantCreate(IndividualPlantBase):
    pass

class IndividualPlantUpdate(BaseModel):
    plantSpeciesId: Optional[int] = Field(None, description="ID of the plant species")
    locationId: Optional[int] = Field(None, description="ID of the location")
    plantTag: Optional[str] = Field(None, min_length=1, max_length=255, description="Unique plant tag")
    plantName: Optional[str] = Field(None, max_length=255, description="Plant name")
    plantingDate: Optional[datetime] = Field(None, description="Date when plant was planted")
    acquisitionSource: Optional[str] = Field(None, max_length=255, description="Source of acquisition")
    healthStatus: Optional[HealthStatus] = Field(None, description="Current health status")
    notes: Optional[str] = Field(None, description="Additional notes")

# Count schema for _count fields (placeholder for future relationships)
class IndividualPlantCount(BaseModel):
    healthAssessments: int = 0
    plantDiagnoses: int = 0
    plantTreatments: int = 0
    images: int = 0

# Response schema with relationships
class IndividualPlantResponse(IndividualPlantBase):
    id: int
    createdAt: datetime
    updatedAt: datetime
    species: Optional[PlantSpeciesResponse] = None
    location: Optional[LocationResponse] = None
    _count: Optional[IndividualPlantCount] = None

    class Config:
        from_attributes = True

# Paginated response schema (matches NestJS format exactly)
class IndividualPlantPaginatedResponse(BaseModel):
    data: List[IndividualPlantResponse]
    total: int
    page: int
    pageSize: int
    totalPages: int

    class Config:
        from_attributes = True

# Statistics response schema
class PlantStatistics(BaseModel):
    totalSpecies: int
    totalIndividualPlants: int
    healthyPlants: int
    diseasedPlants: int
    criticalPlants: int
    healthDistribution: dict

    class Config:
        from_attributes = True

# Forward reference updates will be handled in __init__.py
