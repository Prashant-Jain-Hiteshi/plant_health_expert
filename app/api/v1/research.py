import logging
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.api.deps import get_current_admin
from app.models.user import User
from app.services.research import ResearchService
from app.schemas.research import (
    CreateResearchStudyDto, UpdateResearchStudyDto, ResearchStudyResponse, ResearchStudyPaginatedResponse,
    CreateStudyParticipantDto, UpdateStudyParticipantDto, StudyParticipantResponse,
    CreateResearchFindingDto, UpdateResearchFindingDto, ResearchFindingResponse
)
from app.utils.exceptions import (
    TaxonomyNotFoundException,
    TaxonomyValidationException
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/research", tags=["Research"])


# ==================== RESEARCH STUDY ENDPOINTS ====================

@router.post("/studies", response_model=ResearchStudyResponse, status_code=status.HTTP_201_CREATED)
def create(
    data: CreateResearchStudyDto,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Create research study"""
    try:
        service = ResearchService(db)
        return service.createStudy(data, current_user.tenant_id)
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error creating research study: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to create research study: {str(e)}")

@router.get("/studies", response_model=ResearchStudyPaginatedResponse)
def findAll(
    skip: Optional[int] = Query(0, ge=0, description="Number of records to skip"),
    take: Optional[int] = Query(50, ge=1, le=10000, description="Number of records to take"),
    search: Optional[str] = Query(None, description="Search by study name"),
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get all research studies"""
    try:
        service = ResearchService(db)
        params = {"skip": skip, "take": take, "search": search}
        return service.findAllStudies(params, current_user.tenant_id)
    except Exception as e:
        logger.error(f"❌ Error fetching research studies: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch research studies")

@router.get("/studies/{id}", response_model=ResearchStudyResponse)
def findOne(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get study by ID"""
    try:
        service = ResearchService(db)
        return service.findStudyById(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error fetching research study {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch research study")

@router.put("/studies/{id}", response_model=ResearchStudyResponse)
def update(
    id: int,
    data: UpdateResearchStudyDto,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Update study"""
    try:
        service = ResearchService(db)
        return service.updateStudy(id, data, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error updating research study {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update research study")

@router.delete("/studies/{id}")
def remove(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Delete study"""
    try:
        service = ResearchService(db)
        return service.deleteStudy(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error deleting research study {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to delete research study")


# ==================== STUDY PARTICIPANT ENDPOINTS ====================

@router.post("/participants", response_model=StudyParticipantResponse, status_code=status.HTTP_201_CREATED)
def addParticipant(
    data: CreateStudyParticipantDto,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Add study participant"""
    try:
        service = ResearchService(db)
        return service.addParticipant(data, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error adding study participant: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to add study participant: {str(e)}")

@router.get("/participants/{id}", response_model=StudyParticipantResponse)
def findParticipantById(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get participant by ID"""
    try:
        service = ResearchService(db)
        return service.findParticipantById(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error fetching study participant {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch study participant")

@router.put("/participants/{id}", response_model=StudyParticipantResponse)
def updateParticipant(
    id: int,
    data: UpdateStudyParticipantDto,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Update study participant"""
    try:
        service = ResearchService(db)
        return service.updateParticipant(id, data, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error updating study participant {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update study participant")

@router.delete("/participants/{id}")
def removeParticipant(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Remove study participant"""
    try:
        service = ResearchService(db)
        return service.removeParticipant(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error removing study participant {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to remove study participant")


# ==================== RESEARCH FINDING ENDPOINTS ====================

@router.post("/findings", response_model=ResearchFindingResponse, status_code=status.HTTP_201_CREATED)
def addFinding(
    data: CreateResearchFindingDto,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Add research finding"""
    try:
        service = ResearchService(db)
        return service.addFinding(data, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error adding research finding: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to add research finding: {str(e)}")

@router.get("/findings")
def findAllFindings(
    studyId: Optional[int] = Query(None, description="Filter by study ID"),
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get all findings"""
    try:
        service = ResearchService(db)
        params = {"studyId": studyId}
        return service.findAllFindings(params, current_user.tenant_id)
    except Exception as e:
        logger.error(f"❌ Error fetching research findings: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch research findings")

@router.get("/findings/{id}", response_model=ResearchFindingResponse)
def findFindingById(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get finding by ID"""
    try:
        service = ResearchService(db)
        return service.findFindingById(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error fetching research finding {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch research finding")

@router.put("/findings/{id}", response_model=ResearchFindingResponse)
def updateFinding(
    id: int,
    data: UpdateResearchFindingDto,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Update research finding"""
    try:
        service = ResearchService(db)
        return service.updateFinding(id, data, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error updating research finding {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update research finding")

@router.delete("/findings/{id}")
def deleteFinding(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Delete research finding"""
    try:
        service = ResearchService(db)
        return service.deleteFinding(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error deleting research finding {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to delete research finding")
