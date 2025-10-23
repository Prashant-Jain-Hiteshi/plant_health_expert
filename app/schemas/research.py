from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


# ==================== RESEARCH STUDY SCHEMAS ====================

class ResearchStudyBase(BaseModel):
    studyName: str = Field(..., min_length=1, max_length=200)
    studyType: Optional[str] = Field(None, max_length=100)
    objective: Optional[str] = Field(None, max_length=2000)
    startDate: datetime
    endDate: Optional[datetime] = None
    principalInvestigator: Optional[str] = Field(None, max_length=200)
    status: Optional[str] = Field(None, max_length=50)
    description: Optional[str] = Field(None, max_length=2000)

class CreateResearchStudyDto(ResearchStudyBase):
    startDate: str = Field(..., description="Start date in ISO format")
    endDate: Optional[str] = Field(None, description="End date in ISO format")

class UpdateResearchStudyDto(BaseModel):
    studyName: Optional[str] = Field(None, min_length=1, max_length=200)
    studyType: Optional[str] = Field(None, max_length=100)
    objective: Optional[str] = Field(None, max_length=2000)
    startDate: Optional[str] = Field(None, description="Start date in ISO format")
    endDate: Optional[str] = Field(None, description="End date in ISO format")
    principalInvestigator: Optional[str] = Field(None, max_length=200)
    status: Optional[str] = Field(None, max_length=50)
    description: Optional[str] = Field(None, max_length=2000)

class ResearchStudyCount(BaseModel):
    participants: int = 0
    findings: int = 0

class ResearchStudyResponse(BaseModel):
    id: int
    studyName: str
    studyType: Optional[str] = None
    objective: Optional[str] = None
    startDate: datetime
    endDate: Optional[datetime] = None
    principalInvestigator: Optional[str] = None
    status: Optional[str] = None
    description: Optional[str] = None
    createdAt: datetime
    updatedAt: datetime
    _count: Optional[ResearchStudyCount] = None
    participants: Optional[List[dict]] = None  # Will be populated when needed
    findings: Optional[List[dict]] = None  # Will be populated when needed
    
    class Config:
        from_attributes = True


# ==================== STUDY PARTICIPANT SCHEMAS ====================

class StudyParticipantBase(BaseModel):
    researchStudyId: int
    plantSpeciesId: Optional[int] = None
    individualPlantId: Optional[int] = None
    participantRole: Optional[str] = Field(None, max_length=100)
    enrollmentDate: Optional[datetime] = None
    notes: Optional[str] = Field(None, max_length=2000)

class CreateStudyParticipantDto(StudyParticipantBase):
    enrollmentDate: Optional[str] = Field(None, description="Enrollment date in ISO format")

class UpdateStudyParticipantDto(BaseModel):
    participantRole: Optional[str] = Field(None, max_length=100)
    enrollmentDate: Optional[str] = Field(None, description="Enrollment date in ISO format")
    notes: Optional[str] = Field(None, max_length=2000)

class StudyParticipantResponse(BaseModel):
    id: int
    researchStudyId: int
    plantSpeciesId: Optional[int] = None
    individualPlantId: Optional[int] = None
    participantRole: Optional[str] = None
    enrollmentDate: datetime
    notes: Optional[str] = None
    createdAt: datetime
    updatedAt: datetime
    researchStudy: Optional[dict] = None  # Will contain basic study info
    plantSpecies: Optional[dict] = None  # Will contain basic species info
    individualPlant: Optional[dict] = None  # Will contain basic plant info
    
    class Config:
        from_attributes = True


# ==================== RESEARCH FINDING SCHEMAS ====================

class ResearchFindingBase(BaseModel):
    researchStudyId: int
    plantSpeciesId: Optional[int] = None
    diseaseId: Optional[int] = None
    findingType: Optional[str] = Field(None, max_length=100)
    findingDate: Optional[datetime] = None
    summary: Optional[str] = Field(None, max_length=2000)
    details: Optional[str] = Field(None, max_length=5000)

class CreateResearchFindingDto(ResearchFindingBase):
    findingDate: Optional[str] = Field(None, description="Finding date in ISO format")

class UpdateResearchFindingDto(BaseModel):
    plantSpeciesId: Optional[int] = None
    diseaseId: Optional[int] = None
    findingType: Optional[str] = Field(None, max_length=100)
    findingDate: Optional[str] = Field(None, description="Finding date in ISO format")
    summary: Optional[str] = Field(None, max_length=2000)
    details: Optional[str] = Field(None, max_length=5000)

class ResearchFindingResponse(BaseModel):
    id: int
    researchStudyId: int
    plantSpeciesId: Optional[int] = None
    diseaseId: Optional[int] = None
    findingType: Optional[str] = None
    findingDate: datetime
    summary: Optional[str] = None
    details: Optional[str] = None
    createdAt: datetime
    updatedAt: datetime
    researchStudy: Optional[dict] = None  # Will contain basic study info
    plantSpecies: Optional[dict] = None  # Will contain basic species info
    disease: Optional[dict] = None  # Will contain basic disease info
    
    class Config:
        from_attributes = True


# ==================== PAGINATED RESPONSES ====================

class ResearchStudyPaginatedResponse(BaseModel):
    data: List[ResearchStudyResponse]
    total: int
    page: int
    pageSize: int
    totalPages: int

class StudyParticipantPaginatedResponse(BaseModel):
    data: List[StudyParticipantResponse]
    total: int
    page: int
    pageSize: int
    totalPages: int

class ResearchFindingPaginatedResponse(BaseModel):
    data: List[ResearchFindingResponse]
    total: int
    page: int
    pageSize: int
    totalPages: int


# ==================== SPECIALIZED RESPONSE SCHEMAS ====================

class ResearchStudyWithDetailsResponse(ResearchStudyResponse):
    participants: List[StudyParticipantResponse] = []
    findings: List[ResearchFindingResponse] = []

class StudyParticipantWithDetailsResponse(StudyParticipantResponse):
    researchStudy: Optional[ResearchStudyResponse] = None
    plantSpecies: Optional[dict] = None
    individualPlant: Optional[dict] = None

class ResearchFindingWithDetailsResponse(ResearchFindingResponse):
    researchStudy: Optional[ResearchStudyResponse] = None
    plantSpecies: Optional[dict] = None
    disease: Optional[dict] = None

class StudyStatisticsResponse(BaseModel):
    studyId: int
    studyName: str
    totalParticipants: int
    totalFindings: int
    participantsByRole: dict = {}  # e.g., {"Control Group": 5, "Treatment Group": 8}
    findingsByType: dict = {}  # e.g., {"Disease Resistance": 3, "Growth Rate": 2}
    studyDuration: Optional[int] = None  # Duration in days
    
    class Config:
        from_attributes = True

class ResearchSummaryResponse(BaseModel):
    totalStudies: int
    activeStudies: int
    completedStudies: int
    totalParticipants: int
    totalFindings: int
    recentStudies: List[ResearchStudyResponse] = []
    
    class Config:
        from_attributes = True
