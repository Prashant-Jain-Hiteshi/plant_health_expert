import logging
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.api.deps import get_current_admin
from app.models.user import User
from app.services.disease import DiseasesService
from app.schemas.disease import (
    CreateDiseaseDto, UpdateDiseaseDto, DiseaseResponse, DiseasePaginatedResponse,
    CreateDiseaseSymptomDto, UpdateDiseaseSymptomDto, DiseaseSymptomResponse,
    CreateDiseaseSymptomRelationshipDto, UpdateDiseaseSymptomRelationshipDto, DiseaseSymptomRelationshipResponse,
    CreatePlantDiseaseSusceptibilityDto, UpdatePlantDiseaseSusceptibilityDto, PlantDiseaseSusceptibilityResponse
)
from app.utils.exceptions import (
    TaxonomyNotFoundException,
    TaxonomyValidationException
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/diseases", tags=["Diseases"])


# ==================== DISEASE ENDPOINTS ====================

@router.post("", response_model=DiseaseResponse, status_code=status.HTTP_201_CREATED)
def create(
    data: CreateDiseaseDto,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Create disease"""
    try:
        service = DiseasesService(db)
        return service.createDisease(data, current_user.tenant_id)
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error creating disease: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to create disease: {str(e)}")

@router.get("", response_model=DiseasePaginatedResponse)
def findAll(
    skip: Optional[int] = Query(0, ge=0, description="Number of records to skip"),
    take: Optional[int] = Query(50, ge=1, le=10000, description="Number of records to take"),
    search: Optional[str] = Query(None, description="Search term for disease name, type, pathogen, etc."),
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get all diseases"""
    try:
        service = DiseasesService(db)
        params = {"skip": skip, "take": take, "search": search}
        return service.findAllDiseases(params, current_user.tenant_id)
    except Exception as e:
        logger.error(f"❌ Error fetching diseases: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch diseases")

@router.get("/{id}", response_model=DiseaseResponse)
def findOne(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get disease by ID"""
    try:
        service = DiseasesService(db)
        return service.findDiseaseById(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error fetching disease {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch disease")

@router.put("/{id}", response_model=DiseaseResponse)
def update(
    id: int,
    data: UpdateDiseaseDto,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Update disease"""
    try:
        service = DiseasesService(db)
        return service.updateDisease(id, data, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error updating disease {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update disease")

@router.delete("/{id}")
def remove(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Delete disease"""
    try:
        service = DiseasesService(db)
        return service.deleteDisease(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error deleting disease {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to delete disease")


# ==================== SYMPTOM ENDPOINTS ====================

@router.post("/symptoms", response_model=DiseaseSymptomResponse, status_code=status.HTTP_201_CREATED)
def createSymptom(
    data: CreateDiseaseSymptomDto,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Create symptom"""
    try:
        service = DiseasesService(db)
        return service.createSymptom(data, current_user.tenant_id)
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error creating symptom: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to create symptom: {str(e)}")

@router.get("/symptoms/all")
def findAllSymptoms(
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get all symptoms"""
    try:
        service = DiseasesService(db)
        return service.findAllSymptoms(current_user.tenant_id)
    except Exception as e:
        logger.error(f"❌ Error fetching symptoms: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch symptoms")

@router.get("/symptoms/{id}", response_model=DiseaseSymptomResponse)
def findSymptomById(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get symptom by ID"""
    try:
        service = DiseasesService(db)
        return service.findSymptomById(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error fetching symptom {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch symptom")

@router.put("/symptoms/{id}", response_model=DiseaseSymptomResponse)
def updateSymptom(
    id: int,
    data: UpdateDiseaseSymptomDto,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Update symptom"""
    try:
        service = DiseasesService(db)
        return service.updateSymptom(id, data, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error updating symptom {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update symptom")

@router.delete("/symptoms/{id}")
def deleteSymptom(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Delete symptom"""
    try:
        service = DiseasesService(db)
        return service.deleteSymptom(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error deleting symptom {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to delete symptom")


# ==================== RELATIONSHIP ENDPOINTS ====================

@router.post("/relationships", response_model=DiseaseSymptomRelationshipResponse, status_code=status.HTTP_201_CREATED)
def createRelationship(
    data: CreateDiseaseSymptomRelationshipDto,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Create disease-symptom relationship"""
    try:
        service = DiseasesService(db)
        return service.createRelationship(data, current_user.tenant_id)
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error creating relationship: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to create relationship: {str(e)}")

@router.get("/relationships/{id}", response_model=DiseaseSymptomRelationshipResponse)
def findRelationshipById(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get relationship by ID"""
    try:
        service = DiseasesService(db)
        return service.findRelationshipById(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error fetching relationship {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch relationship")

@router.put("/relationships/{id}", response_model=DiseaseSymptomRelationshipResponse)
def updateRelationship(
    id: int,
    data: UpdateDiseaseSymptomRelationshipDto,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Update disease-symptom relationship"""
    try:
        service = DiseasesService(db)
        return service.updateRelationship(id, data, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error updating relationship {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update relationship")

@router.delete("/relationships/{id}")
def deleteRelationship(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Delete disease-symptom relationship"""
    try:
        service = DiseasesService(db)
        return service.deleteRelationship(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error deleting relationship {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to delete relationship")


# ==================== SUSCEPTIBILITY ENDPOINTS ====================

@router.post("/susceptibilities", response_model=PlantDiseaseSusceptibilityResponse, status_code=status.HTTP_201_CREATED)
def createSusceptibility(
    data: CreatePlantDiseaseSusceptibilityDto,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Create disease susceptibility"""
    try:
        service = DiseasesService(db)
        return service.createSusceptibility(data, current_user.tenant_id)
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error creating susceptibility: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to create susceptibility: {str(e)}")

@router.get("/susceptibilities/species/{speciesId}")
def findSusceptibilities(
    speciesId: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get susceptibilities by species"""
    try:
        service = DiseasesService(db)
        return service.findSusceptibilitiesBySpecies(speciesId, current_user.tenant_id)
    except Exception as e:
        logger.error(f"❌ Error fetching susceptibilities for species {speciesId}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch susceptibilities by species")

@router.get("/susceptibilities/{id}", response_model=PlantDiseaseSusceptibilityResponse)
def findSusceptibilityById(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get susceptibility by ID"""
    try:
        service = DiseasesService(db)
        return service.findSusceptibilityById(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error fetching susceptibility {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch susceptibility")

@router.put("/susceptibilities/{id}", response_model=PlantDiseaseSusceptibilityResponse)
def updateSusceptibility(
    id: int,
    data: UpdatePlantDiseaseSusceptibilityDto,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Update disease susceptibility"""
    try:
        service = DiseasesService(db)
        return service.updateSusceptibility(id, data, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error updating susceptibility {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update susceptibility")

@router.delete("/susceptibilities/{id}")
def deleteSusceptibility(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Delete disease susceptibility"""
    try:
        service = DiseasesService(db)
        return service.deleteSusceptibility(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error deleting susceptibility {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to delete susceptibility")
