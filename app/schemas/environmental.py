from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from decimal import Decimal


# ==================== ENVIRONMENTAL FACTOR SCHEMAS ====================

class EnvironmentalFactorBase(BaseModel):
    factorName: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    unit: Optional[str] = Field(None, max_length=20)
    category: Optional[str] = Field(None, max_length=50)

class CreateEnvironmentalFactorDto(EnvironmentalFactorBase):
    pass

class UpdateEnvironmentalFactorDto(BaseModel):
    factorName: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    unit: Optional[str] = Field(None, max_length=20)
    category: Optional[str] = Field(None, max_length=50)

class EnvironmentalFactorCount(BaseModel):
    measurements: int = 0
    requirements: int = 0
    # alertThresholds: int = 0  # Placeholder for future Alert System

class EnvironmentalFactorResponse(EnvironmentalFactorBase):
    id: int
    createdAt: datetime
    updatedAt: datetime
    _count: Optional[EnvironmentalFactorCount] = None
    # requirements: Optional[List[dict]] = None  # Will be populated when needed
    
    class Config:
        from_attributes = True


# ==================== PLANT ENVIRONMENTAL REQUIREMENT SCHEMAS ====================

class PlantEnvironmentalRequirementBase(BaseModel):
    plantSpeciesId: int
    environmentalFactorId: int
    minValue: Optional[float] = None
    maxValue: Optional[float] = None
    optimalValue: Optional[float] = None
    notes: Optional[str] = Field(None, max_length=1000)

class CreatePlantEnvironmentalRequirementDto(PlantEnvironmentalRequirementBase):
    pass

class UpdatePlantEnvironmentalRequirementDto(BaseModel):
    minValue: Optional[float] = None
    maxValue: Optional[float] = None
    optimalValue: Optional[float] = None
    notes: Optional[str] = Field(None, max_length=1000)

class PlantEnvironmentalRequirementResponse(PlantEnvironmentalRequirementBase):
    id: int
    createdAt: datetime
    updatedAt: datetime
    species: Optional[dict] = None  # Will contain basic species info
    environmentalFactor: Optional[dict] = None  # Will contain basic factor info
    
    class Config:
        from_attributes = True


# ==================== ENVIRONMENTAL MEASUREMENT SCHEMAS ====================

class EnvironmentalMeasurementBase(BaseModel):
    locationId: Optional[int] = None
    environmentalFactorId: int
    measurementValue: float
    measurementTime: Optional[datetime] = None
    notes: Optional[str] = Field(None, max_length=1000)

class CreateEnvironmentalMeasurementDto(EnvironmentalMeasurementBase):
    pass

class EnvironmentalMeasurementResponse(EnvironmentalMeasurementBase):
    id: int
    createdAt: datetime
    updatedAt: datetime
    location: Optional[dict] = None  # Will contain basic location info
    environmentalFactor: Optional[dict] = None  # Will contain basic factor info
    
    class Config:
        from_attributes = True


# ==================== PAGINATED RESPONSES ====================

class EnvironmentalFactorPaginatedResponse(BaseModel):
    data: List[EnvironmentalFactorResponse]
    total: int
    page: int
    pageSize: int
    totalPages: int

class EnvironmentalMeasurementPaginatedResponse(BaseModel):
    data: List[EnvironmentalMeasurementResponse]
    total: int
    page: int
    pageSize: int
    totalPages: int

class PlantEnvironmentalRequirementPaginatedResponse(BaseModel):
    data: List[PlantEnvironmentalRequirementResponse]
    total: int
    page: int
    pageSize: int
    totalPages: int


# ==================== SPECIALIZED RESPONSE SCHEMAS ====================

class EnvironmentalFactorWithRequirementsResponse(EnvironmentalFactorResponse):
    requirements: List[PlantEnvironmentalRequirementResponse] = []

class PlantSpeciesEnvironmentalProfileResponse(BaseModel):
    plantSpeciesId: int
    scientificName: str
    commonName: Optional[str] = None
    requirements: List[PlantEnvironmentalRequirementResponse] = []
    
    class Config:
        from_attributes = True
