from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from decimal import Decimal

# Import taxonomy schemas for relationships
from app.schemas.taxonomy import GenusResponse

# Base schemas for common fields
class PlantSpeciesBase(BaseModel):
    scientificName: str = Field(..., min_length=1, max_length=255)
    commonName: Optional[str] = Field(None, max_length=255)
    genusId: Optional[int] = None
    species: Optional[str] = Field(None, max_length=255)
    description: Optional[str] = None
    nativeRegion: Optional[str] = Field(None, max_length=255)
    growthHabit: Optional[str] = Field(None, max_length=255)
    matureHeight: Optional[float] = Field(None, ge=0)
    matureWidth: Optional[float] = Field(None, ge=0)
    lifeCycleType: Optional[str] = Field(None, max_length=255)
    lightRequirements: Optional[str] = Field(None, max_length=255)
    waterRequirements: Optional[str] = Field(None, max_length=255)
    soilType: Optional[str] = Field(None, max_length=255)
    hardiness: Optional[str] = Field(None, max_length=255)

class PlantSpeciesCreate(PlantSpeciesBase):
    pass

class PlantSpeciesUpdate(BaseModel):
    scientificName: Optional[str] = Field(None, min_length=1, max_length=255)
    commonName: Optional[str] = Field(None, max_length=255)
    genusId: Optional[int] = None
    species: Optional[str] = Field(None, max_length=255)
    description: Optional[str] = None
    nativeRegion: Optional[str] = Field(None, max_length=255)
    growthHabit: Optional[str] = Field(None, max_length=255)
    matureHeight: Optional[float] = Field(None, ge=0)
    matureWidth: Optional[float] = Field(None, ge=0)
    lifeCycleType: Optional[str] = Field(None, max_length=255)
    lightRequirements: Optional[str] = Field(None, max_length=255)
    waterRequirements: Optional[str] = Field(None, max_length=255)
    soilType: Optional[str] = Field(None, max_length=255)
    hardiness: Optional[str] = Field(None, max_length=255)

# Count schema for _count fields
class PlantSpeciesCount(BaseModel):
    individualPlants: int = 0
    environmentalRequirements: int = 0
    diseaseSusceptibilities: int = 0
    images: int = 0

# Response schema with full taxonomy hierarchy
class PlantSpeciesResponse(PlantSpeciesBase):
    id: int
    createdAt: datetime
    updatedAt: datetime
    genus: Optional[GenusResponse] = None
    _count: Optional[PlantSpeciesCount] = None

    class Config:
        from_attributes = True

# Paginated response schema (matches NestJS format exactly)
class PlantSpeciesPaginatedResponse(BaseModel):
    data: List[PlantSpeciesResponse]
    total: int
    page: int
    pageSize: int
    totalPages: int

    class Config:
        from_attributes = True

# Update forward references
PlantSpeciesResponse.model_rebuild()
