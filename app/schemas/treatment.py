from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


# ==================== TREATMENT TYPE SCHEMAS ====================

class TreatmentTypeBase(BaseModel):
    typeName: str = Field(..., min_length=1, max_length=100)
    category: Optional[str] = Field(None, max_length=100)
    description: Optional[str] = Field(None, max_length=2000)

class CreateTreatmentTypeDto(TreatmentTypeBase):
    pass

class UpdateTreatmentTypeDto(BaseModel):
    typeName: Optional[str] = Field(None, min_length=1, max_length=100)
    category: Optional[str] = Field(None, max_length=100)
    description: Optional[str] = Field(None, max_length=2000)

class TreatmentTypeCount(BaseModel):
    treatments: int = 0

class TreatmentTypeResponse(TreatmentTypeBase):
    id: int
    createdAt: datetime
    updatedAt: datetime
    _count: Optional[TreatmentTypeCount] = None
    treatments: Optional[List[dict]] = None  # Will be populated when needed
    
    class Config:
        from_attributes = True


# ==================== TREATMENT SCHEMAS ====================

class TreatmentBase(BaseModel):
    treatmentTypeId: int
    treatmentName: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=2000)
    activeIngredient: Optional[str] = Field(None, max_length=500)
    dosage: Optional[str] = Field(None, max_length=200)
    applicationMethod: Optional[str] = Field(None, max_length=200)
    frequency: Optional[str] = Field(None, max_length=100)
    precautions: Optional[str] = Field(None, max_length=2000)

class CreateTreatmentDto(TreatmentBase):
    pass

class UpdateTreatmentDto(BaseModel):
    treatmentTypeId: Optional[int] = None
    treatmentName: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=2000)
    activeIngredient: Optional[str] = Field(None, max_length=500)
    dosage: Optional[str] = Field(None, max_length=200)
    applicationMethod: Optional[str] = Field(None, max_length=200)
    frequency: Optional[str] = Field(None, max_length=100)
    precautions: Optional[str] = Field(None, max_length=2000)

class TreatmentResponse(TreatmentBase):
    id: int
    createdAt: datetime
    updatedAt: datetime
    treatmentType: Optional[dict] = None  # Will contain basic treatment type info
    plantTreatments: Optional[List[dict]] = None  # Will be populated when needed
    
    class Config:
        from_attributes = True


# ==================== PLANT TREATMENT SCHEMAS ====================

class PlantTreatmentBase(BaseModel):
    individualPlantId: int
    plantDiagnosisId: Optional[int] = None
    treatmentId: int
    startDate: Optional[datetime] = None
    endDate: Optional[datetime] = None
    dosageApplied: Optional[str] = Field(None, max_length=200)
    frequency: Optional[str] = Field(None, max_length=100)
    administeredBy: Optional[str] = Field(None, max_length=200)
    effectiveness: Optional[str] = Field(None, max_length=50)
    notes: Optional[str] = Field(None, max_length=2000)

class CreatePlantTreatmentDto(PlantTreatmentBase):
    individualPlantId: int = Field(..., description="Individual plant ID")
    treatmentId: int = Field(..., description="Treatment ID")

class UpdatePlantTreatmentDto(BaseModel):
    endDate: Optional[datetime] = Field(None, description="End date")
    dosageApplied: Optional[str] = Field(None, max_length=200, description="Dosage applied")
    frequency: Optional[str] = Field(None, max_length=100, description="Frequency")
    administeredBy: Optional[str] = Field(None, max_length=200, description="Person who administered")
    effectiveness: Optional[str] = Field(None, max_length=50, description="Effectiveness")
    notes: Optional[str] = Field(None, max_length=2000, description="Additional notes")

class PlantTreatmentResponse(PlantTreatmentBase):
    id: int
    createdAt: datetime
    updatedAt: datetime
    plant: Optional[dict] = None  # Will contain basic plant info
    plantDiagnosis: Optional[dict] = None  # Will contain basic diagnosis info
    treatment: Optional[dict] = None  # Will contain basic treatment info
    
    class Config:
        from_attributes = True


# ==================== PAGINATED RESPONSES ====================

class TreatmentTypePaginatedResponse(BaseModel):
    data: List[TreatmentTypeResponse]
    total: int
    page: int
    pageSize: int
    totalPages: int

class TreatmentPaginatedResponse(BaseModel):
    data: List[TreatmentResponse]
    total: int
    page: int
    pageSize: int
    totalPages: int

class PlantTreatmentPaginatedResponse(BaseModel):
    data: List[PlantTreatmentResponse]
    total: int
    page: int
    pageSize: int
    totalPages: int


# ==================== SPECIALIZED RESPONSE SCHEMAS ====================

class TreatmentTypeWithTreatmentsResponse(TreatmentTypeResponse):
    treatments: List[TreatmentResponse] = []

class TreatmentWithApplicationsResponse(TreatmentResponse):
    plantTreatments: List[PlantTreatmentResponse] = []

class PlantTreatmentHistoryResponse(BaseModel):
    plantId: int
    plantTag: Optional[str] = None
    plantName: Optional[str] = None
    currentHealthStatus: Optional[str] = None
    treatments: List[PlantTreatmentResponse] = []
    
    class Config:
        from_attributes = True

class TreatmentEffectivenessResponse(BaseModel):
    treatmentId: int
    treatmentName: str
    totalApplications: int
    effectivenessDistribution: dict = {}  # e.g., {"High": 5, "Medium": 3, "Low": 1}
    averageEffectiveness: Optional[str] = None
    
    class Config:
        from_attributes = True
