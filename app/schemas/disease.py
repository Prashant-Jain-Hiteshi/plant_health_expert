from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


# ==================== DISEASE SCHEMAS ====================

class DiseaseBase(BaseModel):
    diseaseName: str = Field(..., min_length=1, max_length=200)
    diseaseType: Optional[str] = Field(None, max_length=100)
    pathogenType: Optional[str] = Field(None, max_length=100)
    description: Optional[str] = Field(None, max_length=2000)
    transmissionMode: Optional[str] = Field(None, max_length=500)
    severity: Optional[str] = Field(None, max_length=50)
    treatment: Optional[str] = Field(None, max_length=2000)

class CreateDiseaseDto(DiseaseBase):
    pass

class UpdateDiseaseDto(BaseModel):
    diseaseName: Optional[str] = Field(None, min_length=1, max_length=200)
    diseaseType: Optional[str] = Field(None, max_length=100)
    pathogenType: Optional[str] = Field(None, max_length=100)
    description: Optional[str] = Field(None, max_length=2000)
    transmissionMode: Optional[str] = Field(None, max_length=500)
    severity: Optional[str] = Field(None, max_length=50)
    treatment: Optional[str] = Field(None, max_length=2000)

class DiseaseCount(BaseModel):
    symptoms: int = 0
    susceptibilities: int = 0
    # plantDiagnoses: int = 0  # Placeholder for future implementation

class DiseaseResponse(DiseaseBase):
    id: int
    createdAt: datetime
    updatedAt: datetime
    _count: Optional[DiseaseCount] = None
    symptoms: Optional[List[dict]] = None  # Will be populated when needed
    susceptibilities: Optional[List[dict]] = None  # Will be populated when needed
    # images: Optional[List[dict]] = None  # Placeholder for future implementation
    
    class Config:
        from_attributes = True


# ==================== DISEASE SYMPTOM SCHEMAS ====================

class DiseaseSymptomBase(BaseModel):
    symptomName: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=2000)
    affectedPart: Optional[str] = Field(None, max_length=100)
    visualIndicators: Optional[str] = Field(None, max_length=1000)

class CreateDiseaseSymptomDto(DiseaseSymptomBase):
    pass

class UpdateDiseaseSymptomDto(BaseModel):
    symptomName: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=2000)
    affectedPart: Optional[str] = Field(None, max_length=100)
    visualIndicators: Optional[str] = Field(None, max_length=1000)

class DiseaseSymptomCount(BaseModel):
    diseaseRelationships: int = 0
    # observedSymptoms: int = 0  # Placeholder for future implementation

class DiseaseSymptomResponse(DiseaseSymptomBase):
    id: int
    createdAt: datetime
    updatedAt: datetime
    _count: Optional[DiseaseSymptomCount] = None
    diseaseRelationships: Optional[List[dict]] = None  # Will be populated when needed
    
    class Config:
        from_attributes = True


# ==================== DISEASE SYMPTOM RELATIONSHIP SCHEMAS ====================

class DiseaseSymptomRelationshipBase(BaseModel):
    diseaseId: int
    symptomId: int
    typicalSeverity: Optional[str] = Field(None, max_length=50)
    progressionStage: Optional[str] = Field(None, max_length=100)

class CreateDiseaseSymptomRelationshipDto(DiseaseSymptomRelationshipBase):
    pass

class UpdateDiseaseSymptomRelationshipDto(BaseModel):
    typicalSeverity: Optional[str] = Field(None, max_length=50)
    progressionStage: Optional[str] = Field(None, max_length=100)

class DiseaseSymptomRelationshipResponse(DiseaseSymptomRelationshipBase):
    id: int
    createdAt: datetime
    updatedAt: datetime
    disease: Optional[dict] = None  # Will contain basic disease info
    symptom: Optional[dict] = None  # Will contain basic symptom info
    
    class Config:
        from_attributes = True


# ==================== PLANT DISEASE SUSCEPTIBILITY SCHEMAS ====================

class PlantDiseaseSusceptibilityBase(BaseModel):
    plantSpeciesId: int
    diseaseId: int
    susceptibilityLevel: Optional[str] = Field(None, max_length=50)
    conditions: Optional[str] = Field(None, max_length=1000)
    notes: Optional[str] = Field(None, max_length=2000)

class CreatePlantDiseaseSusceptibilityDto(PlantDiseaseSusceptibilityBase):
    pass

class UpdatePlantDiseaseSusceptibilityDto(BaseModel):
    plantSpeciesId: Optional[int] = None
    diseaseId: Optional[int] = None
    susceptibilityLevel: Optional[str] = Field(None, max_length=50)
    conditions: Optional[str] = Field(None, max_length=1000)
    notes: Optional[str] = Field(None, max_length=2000)

class PlantDiseaseSusceptibilityResponse(PlantDiseaseSusceptibilityBase):
    id: int
    createdAt: datetime
    updatedAt: datetime
    species: Optional[dict] = None  # Will contain basic species info
    disease: Optional[dict] = None  # Will contain basic disease info
    
    class Config:
        from_attributes = True


# ==================== PAGINATED RESPONSES ====================

class DiseasePaginatedResponse(BaseModel):
    data: List[DiseaseResponse]
    total: int
    page: int
    pageSize: int
    totalPages: int

class DiseaseSymptomPaginatedResponse(BaseModel):
    data: List[DiseaseSymptomResponse]
    total: int
    page: int
    pageSize: int
    totalPages: int

class DiseaseSymptomRelationshipPaginatedResponse(BaseModel):
    data: List[DiseaseSymptomRelationshipResponse]
    total: int
    page: int
    pageSize: int
    totalPages: int

class PlantDiseaseSusceptibilityPaginatedResponse(BaseModel):
    data: List[PlantDiseaseSusceptibilityResponse]
    total: int
    page: int
    pageSize: int
    totalPages: int


# ==================== SPECIALIZED RESPONSE SCHEMAS ====================

class DiseaseWithSymptomsResponse(DiseaseResponse):
    symptoms: List[DiseaseSymptomRelationshipResponse] = []

class DiseaseSymptomWithDiseasesResponse(DiseaseSymptomResponse):
    diseaseRelationships: List[DiseaseSymptomRelationshipResponse] = []

class PlantSpeciesDiseaseProfileResponse(BaseModel):
    plantSpeciesId: int
    scientificName: str
    commonName: Optional[str] = None
    susceptibilities: List[PlantDiseaseSusceptibilityResponse] = []
    
    class Config:
        from_attributes = True
