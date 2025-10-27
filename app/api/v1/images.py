import logging
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query, UploadFile, File, Form
from fastapi.responses import FileResponse, StreamingResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.api.deps import get_current_admin
from app.models.user import User
from app.services.images import ImagesService
from app.schemas.images import (
    CreateImageGroupDto, UpdateImageGroupDto, ImageGroupResponse,
    CreateImageBatchDto, UpdateImageBatchDto, ImageBatchResponse,
    UploadImageDto, UpdateImageDto, ImageResponse, ImageQueryDto, ImagePaginatedResponse
)
from app.utils.exceptions import (
    TaxonomyNotFoundException,
    TaxonomyValidationException
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/images", tags=["Images"])


# ==================== IMAGE GROUPS ====================

@router.post("/groups", response_model=ImageGroupResponse, status_code=status.HTTP_201_CREATED)
def create_group(
    data: CreateImageGroupDto,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Create image group"""
    try:
        service = ImagesService(db)
        return service.createGroup(data, current_user.tenant_id)
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error creating image group: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to create image group")


@router.get("/groups")
def find_all_groups(
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get all image groups"""
    try:
        service = ImagesService(db)
        return service.findAllGroups(current_user.tenant_id)
    except Exception as e:
        logger.error(f"❌ Error fetching image groups: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch image groups")


# ==================== IMAGE BATCHES ====================

@router.post("/batches", response_model=ImageBatchResponse, status_code=status.HTTP_201_CREATED)
def create_batch(
    data: CreateImageBatchDto,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Create image batch"""
    try:
        service = ImagesService(db)
        return service.createBatch(data, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error creating image batch: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to create image batch")


@router.get("/batches")
def find_all_batches(
    groupId: Optional[int] = Query(None, description="Filter by group ID"),
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get all image batches"""
    try:
        service = ImagesService(db)
        return service.findAllBatches(current_user.tenant_id, groupId)
    except Exception as e:
        logger.error(f"❌ Error fetching image batches: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch image batches")


# ==================== IMAGE UPLOAD & MANAGEMENT ====================

@router.post("/upload", response_model=ImageResponse, status_code=status.HTTP_201_CREATED)
async def upload_image(
    file: UploadFile = File(...),
    imageBatchId: Optional[int] = Form(None),
    plantSpeciesId: Optional[int] = Form(None),
    individualPlantId: Optional[int] = Form(None),
    diseaseId: Optional[int] = Form(None),
    healthAssessmentId: Optional[int] = Form(None),
    captureDate: Optional[str] = Form(None),
    captureLocation: Optional[str] = Form(None),
    capturedBy: Optional[str] = Form(None),
    tags: Optional[str] = Form(None),
    notes: Optional[str] = Form(None),
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Upload image with metadata"""
    try:
        # Create metadata object
        metadata = UploadImageDto(
            imageBatchId=imageBatchId,
            plantSpeciesId=plantSpeciesId,
            individualPlantId=individualPlantId,
            diseaseId=diseaseId,
            healthAssessmentId=healthAssessmentId,
            captureDate=captureDate,
            captureLocation=captureLocation,
            capturedBy=capturedBy,
            tags=tags,
            notes=notes
        )
        
        service = ImagesService(db)
        return await service.uploadImage(file, metadata, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error uploading image: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to upload image")


@router.get("", response_model=ImagePaginatedResponse)
def find_all(
    skip: Optional[int] = Query(0, ge=0, description="Number of records to skip"),
    take: Optional[int] = Query(50, ge=1, le=10000, description="Number of records to take"),
    batchId: Optional[int] = Query(None, description="Filter by batch ID"),
    speciesId: Optional[int] = Query(None, description="Filter by species ID"),
    plantId: Optional[int] = Query(None, description="Filter by plant ID"),
    diseaseId: Optional[int] = Query(None, description="Filter by disease ID"),
    search: Optional[str] = Query(None, description="Search by filename or tags"),
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get all images with filters and search"""
    try:
        query_params = ImageQueryDto(
            skip=skip,
            take=take,
            batchId=batchId,
            speciesId=speciesId,
            plantId=plantId,
            diseaseId=diseaseId,
            search=search
        )
        
        service = ImagesService(db)
        return service.findAllImages(query_params, current_user.tenant_id)
    except Exception as e:
        logger.error(f"❌ Error fetching images: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch images")


@router.get("/{id}", response_model=ImageResponse)
def find_one(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get image by ID"""
    try:
        service = ImagesService(db)
        return service.findImageById(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error fetching image: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch image")


@router.put("/{id}", response_model=ImageResponse)
def update(
    id: int,
    data: UpdateImageDto,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Update image metadata"""
    try:
        service = ImagesService(db)
        return service.updateImage(id, data, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error updating image: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update image")


@router.delete("/{id}")
def remove(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Delete image and file"""
    try:
        service = ImagesService(db)
        return service.deleteImage(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error deleting image: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to delete image")


# ==================== IMAGE FILE SERVING ====================

@router.get("/{id}/file")
async def get_file(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get image file for viewing/download"""
    try:
        service = ImagesService(db)
        file_info = service.getImageFile(id, current_user.tenant_id)
        
        return FileResponse(
            path=file_info["filePath"],
            media_type=file_info["mimeType"],
            filename=file_info["fileName"],
            headers={"Content-Disposition": f"inline; filename=\"{file_info['fileName']}\""}
        )
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error serving image file: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to serve image file")


@router.get("/{id}/download")
async def download_file(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Download image file"""
    try:
        service = ImagesService(db)
        file_info = service.getImageFile(id, current_user.tenant_id)
        
        return FileResponse(
            path=file_info["filePath"],
            media_type=file_info["mimeType"],
            filename=file_info["fileName"],
            headers={"Content-Disposition": f"attachment; filename=\"{file_info['fileName']}\""}
        )
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error downloading image file: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to download image file")
