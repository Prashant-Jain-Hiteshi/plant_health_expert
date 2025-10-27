from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


# ==================== ENUMS ====================

class ProcessStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class ProcessingStatus(str, Enum):
    UPLOADED = "uploaded"
    PROCESSING = "processing"
    PROCESSED = "processed"
    FAILED = "failed"


# ==================== IMAGE GROUP SCHEMAS ====================

class CreateImageGroupDto(BaseModel):
    groupName: str = Field(..., description="Name of the image group", example="Spring 2024 Collection")
    description: Optional[str] = Field(None, description="Description of the group", example="Images collected during spring season")


class UpdateImageGroupDto(BaseModel):
    groupName: Optional[str] = Field(None, description="Name of the image group", example="Spring 2024 Collection")
    description: Optional[str] = Field(None, description="Description of the group", example="Images collected during spring season")


class ImageGroupResponse(BaseModel):
    id: int
    groupName: str
    description: Optional[str] = None
    createdAt: datetime
    updatedAt: datetime
    _count: Optional[dict] = None

    class Config:
        from_attributes = True


# ==================== IMAGE BATCH SCHEMAS ====================

class CreateImageBatchDto(BaseModel):
    imageGroupId: int = Field(..., description="Image group ID", example=1)
    batchName: str = Field(..., description="Name of the batch", example="Batch 001")
    uploadedBy: Optional[str] = Field(None, description="Person who uploaded", example="John Doe")
    processStatus: Optional[ProcessStatus] = Field(ProcessStatus.PENDING, description="Processing status")
    notes: Optional[str] = Field(None, description="Additional notes", example="High-resolution images")


class UpdateImageBatchDto(BaseModel):
    batchName: Optional[str] = Field(None, description="Name of the batch", example="Batch 001")
    processStatus: Optional[ProcessStatus] = Field(None, description="Processing status")
    notes: Optional[str] = Field(None, description="Additional notes", example="Processing completed")


class ImageBatchResponse(BaseModel):
    id: int
    imageGroupId: int
    batchName: str
    uploadDate: datetime
    uploadedBy: Optional[str] = None
    processStatus: str
    notes: Optional[str] = None
    createdAt: datetime
    updatedAt: datetime
    imageGroup: Optional[ImageGroupResponse] = None
    _count: Optional[dict] = None

    class Config:
        from_attributes = True


# ==================== IMAGE SCHEMAS ====================

class UploadImageDto(BaseModel):
    imageBatchId: Optional[int] = Field(None, description="Image batch ID", example=1)
    plantSpeciesId: Optional[int] = Field(None, description="Plant species ID", example=1)
    individualPlantId: Optional[int] = Field(None, description="Individual plant ID", example=1)
    diseaseId: Optional[int] = Field(None, description="Disease ID", example=1)
    healthAssessmentId: Optional[int] = Field(None, description="Health assessment ID", example=1)
    captureDate: Optional[datetime] = Field(None, description="Capture date", example="2024-01-15T10:30:00Z")
    captureLocation: Optional[str] = Field(None, description="Capture location", example="Greenhouse A")
    capturedBy: Optional[str] = Field(None, description="Person who captured the image", example="Jane Smith")
    tags: Optional[str] = Field(None, description="Tags (comma-separated)", example="leaf,disease,close-up")
    notes: Optional[str] = Field(None, description="Additional notes", example="Shows early symptoms")


class UpdateImageDto(BaseModel):
    imageBatchId: Optional[int] = Field(None, description="Image batch ID", example=1)
    plantSpeciesId: Optional[int] = Field(None, description="Plant species ID", example=1)
    individualPlantId: Optional[int] = Field(None, description="Individual plant ID", example=1)
    diseaseId: Optional[int] = Field(None, description="Disease ID", example=1)
    healthAssessmentId: Optional[int] = Field(None, description="Health assessment ID", example=1)
    captureDate: Optional[datetime] = Field(None, description="Capture date", example="2024-01-15T10:30:00Z")
    captureLocation: Optional[str] = Field(None, description="Capture location", example="Greenhouse A")
    capturedBy: Optional[str] = Field(None, description="Person who captured the image", example="Jane Smith")
    processingStatus: Optional[ProcessingStatus] = Field(None, description="Processing status")
    analysisResults: Optional[str] = Field(None, description="Analysis results (JSON string)", example='{"confidence": 0.95}')
    tags: Optional[str] = Field(None, description="Tags (comma-separated)", example="leaf,disease,close-up")
    notes: Optional[str] = Field(None, description="Additional notes", example="Shows early symptoms")


class ImageQueryDto(BaseModel):
    skip: Optional[int] = Field(0, description="Number of records to skip", example=0)
    take: Optional[int] = Field(20, description="Number of records to take", example=20)
    batchId: Optional[int] = Field(None, description="Filter by batch ID", example=1)
    speciesId: Optional[int] = Field(None, description="Filter by species ID", example=1)
    plantId: Optional[int] = Field(None, description="Filter by plant ID", example=1)
    diseaseId: Optional[int] = Field(None, description="Filter by disease ID", example=1)
    search: Optional[str] = Field(None, description="Search by filename or tags", example="leaf")


# ==================== RESPONSE SCHEMAS ====================

class PlantSpeciesBasic(BaseModel):
    id: int
    scientificName: str
    commonName: Optional[str] = None

    class Config:
        from_attributes = True


class IndividualPlantBasic(BaseModel):
    id: int
    plantTag: str
    plantName: Optional[str] = None

    class Config:
        from_attributes = True


class DiseaseBasic(BaseModel):
    id: int
    diseaseName: str

    class Config:
        from_attributes = True


class HealthAssessmentBasic(BaseModel):
    id: int
    assessmentDate: datetime
    overallHealth: Optional[str] = None

    class Config:
        from_attributes = True


class ImageResponse(BaseModel):
    id: int
    imageBatchId: Optional[int] = None
    plantSpeciesId: Optional[int] = None
    individualPlantId: Optional[int] = None
    diseaseId: Optional[int] = None
    healthAssessmentId: Optional[int] = None
    fileName: str
    filePath: str
    fileSize: Optional[int] = None
    mimeType: Optional[str] = None
    captureDate: Optional[datetime] = None
    captureLocation: Optional[str] = None
    capturedBy: Optional[str] = None
    processingStatus: str
    analysisResults: Optional[str] = None
    tags: Optional[str] = None
    notes: Optional[str] = None
    createdAt: datetime
    updatedAt: datetime
    imageBatch: Optional[ImageBatchResponse] = None
    plantSpecies: Optional[PlantSpeciesBasic] = None
    individualPlant: Optional[IndividualPlantBasic] = None
    disease: Optional[DiseaseBasic] = None
    healthAssessment: Optional[HealthAssessmentBasic] = None

    class Config:
        from_attributes = True


class ImagePaginatedResponse(BaseModel):
    data: List[ImageResponse]
    total: int
    page: int
    totalPages: int

    class Config:
        from_attributes = True
