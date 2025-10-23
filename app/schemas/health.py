from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


# ==================== HEALTH ASSESSMENT SCHEMAS ====================

class HealthAssessmentBase(BaseModel):
    plantId: int  # Maps to individualPlantId in model
    assessmentDate: Optional[datetime] = None
    overallHealth: Optional[str] = Field(None, max_length=100)
    growthRate: Optional[str] = Field(None, max_length=100)
    colorQuality: Optional[str] = Field(None, max_length=100)
    structuralIntegrity: Optional[str] = Field(None, max_length=100)
    notes: Optional[str] = Field(None, max_length=2000)
    assessedBy: Optional[str] = Field(None, max_length=200)

class CreateHealthAssessmentDto(HealthAssessmentBase):
    plantId: int = Field(..., description="Individual plant ID")

class UpdateHealthAssessmentDto(BaseModel):
    assessmentDate: Optional[datetime] = Field(None, description="Assessment date")
    overallHealth: Optional[str] = Field(None, max_length=100, description="Overall health status")
    growthRate: Optional[str] = Field(None, max_length=100, description="Growth rate")
    colorQuality: Optional[str] = Field(None, max_length=100, description="Color quality")
    structuralIntegrity: Optional[str] = Field(None, max_length=100, description="Structural integrity")
    notes: Optional[str] = Field(None, max_length=2000, description="Additional notes")
    assessedBy: Optional[str] = Field(None, max_length=200, description="Person who assessed")

class HealthAssessmentResponse(BaseModel):
    id: int
    individualPlantId: int
    assessmentDate: datetime
    overallHealth: Optional[str] = None
    growthRate: Optional[str] = None
    colorQuality: Optional[str] = None
    structuralIntegrity: Optional[str] = None
    notes: Optional[str] = None
    assessedBy: Optional[str] = None
    createdAt: datetime
    updatedAt: datetime
    plant: Optional[dict] = None  # Will contain basic plant info
    observedSymptoms: Optional[List[dict]] = None  # Will be populated when needed
    plantDiagnoses: Optional[List[dict]] = None  # Will be populated when needed
    # images: Optional[List[dict]] = None  # Placeholder for future implementation
    
    class Config:
        from_attributes = True


# ==================== OBSERVED SYMPTOM SCHEMAS ====================

class ObservedSymptomBase(BaseModel):
    healthAssessmentId: int
    symptomId: int
    severity: Optional[str] = Field(None, max_length=50)
    location: Optional[str] = Field(None, max_length=200)  # Location on plant
    notes: Optional[str] = Field(None, max_length=2000)

class CreateObservedSymptomDto(ObservedSymptomBase):
    healthAssessmentId: int = Field(..., description="Health assessment ID")
    symptomId: int = Field(..., description="Symptom ID")

class UpdateObservedSymptomDto(BaseModel):
    severity: Optional[str] = Field(None, max_length=50, description="Severity of symptom")
    location: Optional[str] = Field(None, max_length=200, description="Location on plant")
    notes: Optional[str] = Field(None, max_length=2000, description="Additional notes")

class ObservedSymptomResponse(ObservedSymptomBase):
    id: int
    createdAt: datetime
    updatedAt: datetime
    healthAssessment: Optional[dict] = None  # Will contain basic assessment info
    symptom: Optional[dict] = None  # Will contain basic symptom info
    
    class Config:
        from_attributes = True


# ==================== PLANT DIAGNOSIS SCHEMAS ====================

class PlantDiagnosisBase(BaseModel):
    individualPlantId: int
    healthAssessmentId: Optional[int] = None
    diseaseId: int
    diagnosisDate: Optional[datetime] = None
    confidence: Optional[str] = Field(None, max_length=50)
    diagnosedBy: Optional[str] = Field(None, max_length=200)
    notes: Optional[str] = Field(None, max_length=2000)

class CreatePlantDiagnosisDto(PlantDiagnosisBase):
    individualPlantId: int = Field(..., description="Individual plant ID")
    diseaseId: int = Field(..., description="Disease ID")

class UpdatePlantDiagnosisDto(BaseModel):
    healthAssessmentId: Optional[int] = Field(None, description="Health assessment ID")
    diagnosisDate: Optional[datetime] = Field(None, description="Diagnosis date")
    confidence: Optional[str] = Field(None, max_length=50, description="Confidence level")
    diagnosedBy: Optional[str] = Field(None, max_length=200, description="Person who diagnosed")
    notes: Optional[str] = Field(None, max_length=2000, description="Additional notes")

class PlantDiagnosisResponse(PlantDiagnosisBase):
    id: int
    createdAt: datetime
    updatedAt: datetime
    plant: Optional[dict] = None  # Will contain basic plant info
    healthAssessment: Optional[dict] = None  # Will contain basic assessment info
    disease: Optional[dict] = None  # Will contain basic disease info
    # plantTreatments: Optional[List[dict]] = None  # Placeholder for future implementation
    
    class Config:
        from_attributes = True


# ==================== PAGINATED RESPONSES ====================

class HealthAssessmentPaginatedResponse(BaseModel):
    data: List[HealthAssessmentResponse]
    total: int
    page: int
    pageSize: int
    totalPages: int

class PlantDiagnosisPaginatedResponse(BaseModel):
    data: List[PlantDiagnosisResponse]
    total: int
    page: int
    pageSize: int
    totalPages: int


# ==================== SPECIALIZED RESPONSE SCHEMAS ====================

class HealthAssessmentWithDetailsResponse(HealthAssessmentResponse):
    observedSymptoms: List[ObservedSymptomResponse] = []
    plantDiagnoses: List[PlantDiagnosisResponse] = []

class PlantHealthHistoryResponse(BaseModel):
    plantId: int
    plantTag: Optional[str] = None
    plantName: Optional[str] = None
    currentHealthStatus: Optional[str] = None
    assessments: List[HealthAssessmentResponse] = []
    diagnoses: List[PlantDiagnosisResponse] = []
    
    class Config:
        from_attributes = True

class PlantDiagnosisWithTreatmentsResponse(PlantDiagnosisResponse):
    # plantTreatments: List[dict] = []  # Placeholder for future implementation
    pass
