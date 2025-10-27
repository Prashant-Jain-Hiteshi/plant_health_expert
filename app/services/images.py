import logging
import os
import uuid
from pathlib import Path
from typing import Optional, List, Dict, Any
from fastapi import HTTPException, UploadFile, status
from sqlalchemy.orm import Session, joinedload
from sqlalchemy.exc import IntegrityError
from sqlalchemy import and_, or_

from app.models import (
    ImageGroup, ImageBatch, Image, 
    PlantSpecies, IndividualPlant, Disease, HealthAssessment
)
from app.schemas.images import (
    CreateImageGroupDto, UpdateImageGroupDto,
    CreateImageBatchDto, UpdateImageBatchDto,
    UploadImageDto, UpdateImageDto, ImageQueryDto
)
from app.utils.exceptions import TaxonomyNotFoundException, TaxonomyValidationException

logger = logging.getLogger(__name__)


class ImagesService:
    def __init__(self, db: Session):
        self.db = db
        
        # File upload configuration
        self.ALLOWED_MIME_TYPES = [
            'image/jpeg',
            'image/jpg', 
            'image/png',
            'image/gif',
            'image/webp',
            'image/bmp',
            'image/tiff',
        ]
        self.MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
        self.UPLOAD_DIR = os.getenv('UPLOAD_DIR', './uploads')

    # ==================== IMAGE GROUPS ====================

    def createGroup(self, data: CreateImageGroupDto, tenant_id: str) -> ImageGroup:
        """Create image group"""
        try:
            db_group = ImageGroup(
                tenant_id=tenant_id,
                groupName=data.groupName,
                description=data.description
            )
            
            self.db.add(db_group)
            self.db.commit()
            self.db.refresh(db_group)
            
            logger.info(f"✅ Created image group: {db_group.id}")
            return db_group
            
        except IntegrityError as e:
            self.db.rollback()
            logger.error(f"❌ Integrity error creating image group: {str(e)}")
            raise TaxonomyValidationException("Failed to create image group")
        except Exception as e:
            self.db.rollback()
            logger.error(f"❌ Error creating image group: {str(e)}")
            raise

    def findAllGroups(self, tenant_id: str) -> List[ImageGroup]:
        """Get all image groups for tenant"""
        try:
            groups = self.db.query(ImageGroup).filter(
                ImageGroup.tenant_id == tenant_id
            ).all()
            
            # Add count of batches for each group
            for group in groups:
                batch_count = self.db.query(ImageBatch).filter(
                    and_(
                        ImageBatch.imageGroupId == group.id,
                        ImageBatch.tenant_id == tenant_id
                    )
                ).count()
                group._count = {"imageBatches": batch_count}
            
            return groups
            
        except Exception as e:
            logger.error(f"❌ Error fetching image groups: {str(e)}")
            raise

    # ==================== IMAGE BATCHES ====================

    def createBatch(self, data: CreateImageBatchDto, tenant_id: str) -> ImageBatch:
        """Create image batch"""
        try:
            # Verify image group exists and belongs to tenant
            group = self.db.query(ImageGroup).filter(
                and_(
                    ImageGroup.id == data.imageGroupId,
                    ImageGroup.tenant_id == tenant_id
                )
            ).first()
            
            if not group:
                raise TaxonomyNotFoundException(f"Image group with ID {data.imageGroupId} not found")
            
            db_batch = ImageBatch(
                tenant_id=tenant_id,
                imageGroupId=data.imageGroupId,
                batchName=data.batchName,
                uploadedBy=data.uploadedBy,
                processStatus=data.processStatus.value if data.processStatus else "pending",
                notes=data.notes
            )
            
            self.db.add(db_batch)
            self.db.commit()
            self.db.refresh(db_batch)
            
            # Load the group relationship
            db_batch = self.db.query(ImageBatch).options(
                joinedload(ImageBatch.image_group)
            ).filter(ImageBatch.id == db_batch.id).first()
            
            logger.info(f"✅ Created image batch: {db_batch.id}")
            return db_batch
            
        except TaxonomyNotFoundException:
            self.db.rollback()
            raise
        except IntegrityError as e:
            self.db.rollback()
            logger.error(f"❌ Integrity error creating image batch: {str(e)}")
            raise TaxonomyValidationException("Failed to create image batch")
        except Exception as e:
            self.db.rollback()
            logger.error(f"❌ Error creating image batch: {str(e)}")
            raise

    def findAllBatches(self, tenant_id: str, group_id: Optional[int] = None) -> List[ImageBatch]:
        """Get all image batches for tenant, optionally filtered by group"""
        try:
            query = self.db.query(ImageBatch).options(
                joinedload(ImageBatch.image_group)
            ).filter(ImageBatch.tenant_id == tenant_id)
            
            if group_id:
                query = query.filter(ImageBatch.imageGroupId == group_id)
            
            batches = query.order_by(ImageBatch.uploadDate.desc()).all()
            
            # Add count of images for each batch
            for batch in batches:
                image_count = self.db.query(Image).filter(
                    and_(
                        Image.imageBatchId == batch.id,
                        Image.tenant_id == tenant_id
                    )
                ).count()
                batch._count = {"images": image_count}
            
            return batches
            
        except Exception as e:
            logger.error(f"❌ Error fetching image batches: {str(e)}")
            raise

    # ==================== IMAGE UPLOAD & MANAGEMENT ====================

    def _validate_file(self, file: UploadFile) -> None:
        """Validate uploaded file"""
        if not file:
            raise TaxonomyValidationException("No file provided")
        
        if file.content_type not in self.ALLOWED_MIME_TYPES:
            raise TaxonomyValidationException(
                f"Invalid file type. Allowed types: {', '.join(self.ALLOWED_MIME_TYPES)}"
            )
        
        # Note: file.size might not be available in all cases
        # We'll check size after reading if needed

    def _ensure_upload_directory(self) -> None:
        """Ensure upload directory exists"""
        upload_path = Path(self.UPLOAD_DIR)
        upload_path.mkdir(parents=True, exist_ok=True)

    def _generate_filename(self, original_filename: str) -> str:
        """Generate unique filename"""
        file_extension = Path(original_filename).suffix
        unique_name = f"{uuid.uuid4().hex}{file_extension}"
        return unique_name

    async def uploadImage(self, file: UploadFile, metadata: UploadImageDto, tenant_id: str) -> Image:
        """Upload image with metadata"""
        try:
            # Validate file
            self._validate_file(file)
            
            # Read file content
            file_content = await file.read()
            file_size = len(file_content)
            
            # Check file size
            if file_size > self.MAX_FILE_SIZE:
                raise TaxonomyValidationException(
                    f"File size exceeds maximum allowed size of {self.MAX_FILE_SIZE / 1024 / 1024}MB"
                )
            
            # Ensure upload directory exists
            self._ensure_upload_directory()
            
            # Generate unique filename and path
            unique_filename = self._generate_filename(file.filename)
            file_path = os.path.join(self.UPLOAD_DIR, unique_filename)
            
            # Write file to disk
            with open(file_path, "wb") as f:
                f.write(file_content)
            
            # Validate foreign key relationships if provided
            self._validate_relationships(metadata, tenant_id)
            
            # Create database record
            db_image = Image(
                tenant_id=tenant_id,
                imageBatchId=metadata.imageBatchId,
                plantSpeciesId=metadata.plantSpeciesId,
                individualPlantId=metadata.individualPlantId,
                diseaseId=metadata.diseaseId,
                healthAssessmentId=metadata.healthAssessmentId,
                fileName=file.filename,
                filePath=file_path,
                fileSize=file_size,
                mimeType=file.content_type,
                captureDate=metadata.captureDate,
                captureLocation=metadata.captureLocation,
                capturedBy=metadata.capturedBy,
                processingStatus="uploaded",
                tags=metadata.tags,
                notes=metadata.notes
            )
            
            self.db.add(db_image)
            self.db.commit()
            self.db.refresh(db_image)
            
            logger.info(f"✅ Uploaded image: {db_image.id}")
            return db_image
            
        except TaxonomyValidationException:
            self.db.rollback()
            # Clean up file if it was created
            if 'file_path' in locals() and os.path.exists(file_path):
                os.remove(file_path)
            raise
        except Exception as e:
            self.db.rollback()
            # Clean up file if it was created
            if 'file_path' in locals() and os.path.exists(file_path):
                os.remove(file_path)
            logger.error(f"❌ Error uploading image: {str(e)}")
            raise

    def _validate_relationships(self, metadata: UploadImageDto, tenant_id: str) -> None:
        """Validate that referenced entities exist and belong to tenant"""
        if metadata.imageBatchId:
            batch = self.db.query(ImageBatch).filter(
                and_(
                    ImageBatch.id == metadata.imageBatchId,
                    ImageBatch.tenant_id == str(tenant_id)
                )
            ).first()
            if not batch:
                raise TaxonomyNotFoundException(f"Image batch with ID {metadata.imageBatchId} not found")
        
        if metadata.plantSpeciesId:
            species = self.db.query(PlantSpecies).filter(
                and_(
                    PlantSpecies.id == metadata.plantSpeciesId,
                    PlantSpecies.tenant_id == str(tenant_id)
                )
            ).first()
            if not species:
                raise TaxonomyNotFoundException(f"Plant species with ID {metadata.plantSpeciesId} not found")
        
        if metadata.individualPlantId:
            plant = self.db.query(IndividualPlant).filter(
                and_(
                    IndividualPlant.id == metadata.individualPlantId,
                    IndividualPlant.tenant_id == str(tenant_id)
                )
            ).first()
            if not plant:
                raise TaxonomyNotFoundException(f"Individual plant with ID {metadata.individualPlantId} not found")
        
        if metadata.diseaseId:
            disease = self.db.query(Disease).filter(
                and_(
                    Disease.id == metadata.diseaseId,
                    Disease.tenant_id == str(tenant_id)
                )
            ).first()
            if not disease:
                raise TaxonomyNotFoundException(f"Disease with ID {metadata.diseaseId} not found")
        
        if metadata.healthAssessmentId:
            assessment = self.db.query(HealthAssessment).filter(
                and_(
                    HealthAssessment.id == metadata.healthAssessmentId,
                    HealthAssessment.tenant_id == str(tenant_id)
                )
            ).first()
            if not assessment:
                raise TaxonomyNotFoundException(f"Health assessment with ID {metadata.healthAssessmentId} not found")

    # ==================== IMAGE QUERIES ====================

    def findAllImages(self, params: ImageQueryDto, tenant_id: str) -> Dict[str, Any]:
        """Find all images with filters and pagination"""
        try:
            skip = params.skip or 0
            take = min(params.take or 50, 10000)  # Max 10000 records
            
            # Build base query
            query = self.db.query(Image).filter(Image.tenant_id == tenant_id)
            
            # Apply filters
            if params.batchId:
                query = query.filter(Image.imageBatchId == params.batchId)
            if params.speciesId:
                query = query.filter(Image.plantSpeciesId == params.speciesId)
            if params.plantId:
                query = query.filter(Image.individualPlantId == params.plantId)
            if params.diseaseId:
                query = query.filter(Image.diseaseId == params.diseaseId)
            
            # Apply search
            if params.search:
                search_term = f"%{params.search}%"
                query = query.filter(
                    or_(
                        Image.fileName.ilike(search_term),
                        Image.tags.ilike(search_term),
                        Image.notes.ilike(search_term)
                    )
                )
            
            # Get total count
            total = query.count()
            
            # Apply pagination and load relationships
            images = query.options(
                joinedload(Image.image_batch),
                joinedload(Image.plant_species),
                joinedload(Image.individual_plant),
                joinedload(Image.disease),
                joinedload(Image.health_assessment)
            ).order_by(Image.createdAt.desc()).offset(skip).limit(take).all()
            
            # Calculate pagination info
            page = (skip // take) + 1
            total_pages = (total + take - 1) // take
            
            return {
                "data": images,
                "total": total,
                "page": page,
                "totalPages": total_pages
            }
            
        except Exception as e:
            logger.error(f"❌ Error fetching images: {str(e)}")
            raise

    def findImageById(self, image_id: int, tenant_id: str) -> Image:
        """Find image by ID"""
        try:
            image = self.db.query(Image).options(
                joinedload(Image.image_batch).joinedload(ImageBatch.image_group),
                joinedload(Image.plant_species),
                joinedload(Image.individual_plant),
                joinedload(Image.disease),
                joinedload(Image.health_assessment)
            ).filter(
                and_(
                    Image.id == image_id,
                    Image.tenant_id == tenant_id
                )
            ).first()
            
            if not image:
                raise TaxonomyNotFoundException(f"Image with ID {image_id} not found")
            
            return image
            
        except TaxonomyNotFoundException:
            raise
        except Exception as e:
            logger.error(f"❌ Error fetching image: {str(e)}")
            raise

    def updateImage(self, image_id: int, data: UpdateImageDto, tenant_id: str) -> Image:
        """Update image metadata"""
        try:
            # Find existing image
            image = self.findImageById(image_id, tenant_id)
            
            # Validate relationships if being updated
            if any([data.imageBatchId, data.plantSpeciesId, data.individualPlantId, 
                   data.diseaseId, data.healthAssessmentId]):
                # Create a temporary UploadImageDto for validation
                temp_metadata = UploadImageDto(
                    imageBatchId=data.imageBatchId,
                    plantSpeciesId=data.plantSpeciesId,
                    individualPlantId=data.individualPlantId,
                    diseaseId=data.diseaseId,
                    healthAssessmentId=data.healthAssessmentId
                )
                self._validate_relationships(temp_metadata, tenant_id)
            
            # Update fields
            update_data = data.dict(exclude_unset=True)
            for field, value in update_data.items():
                if hasattr(image, field):
                    setattr(image, field, value)
            
            self.db.commit()
            self.db.refresh(image)
            
            # Reload with relationships
            image = self.findImageById(image_id, tenant_id)
            
            logger.info(f"✅ Updated image: {image_id}")
            return image
            
        except TaxonomyNotFoundException:
            self.db.rollback()
            raise
        except Exception as e:
            self.db.rollback()
            logger.error(f"❌ Error updating image: {str(e)}")
            raise

    def deleteImage(self, image_id: int, tenant_id: str) -> dict:
        """Delete image and file"""
        try:
            # Find existing image
            image = self.findImageById(image_id, tenant_id)
            
            # Delete file from disk
            if os.path.exists(image.filePath):
                try:
                    os.remove(image.filePath)
                    logger.info(f"🗑️ Deleted file: {image.filePath}")
                except Exception as e:
                    logger.warning(f"⚠️ Could not delete file {image.filePath}: {str(e)}")
            
            # Delete database record
            self.db.delete(image)
            self.db.commit()
            
            logger.info(f"✅ Deleted image: {image_id}")
            return {"message": "Image deleted successfully"}
            
        except TaxonomyNotFoundException:
            self.db.rollback()
            raise
        except Exception as e:
            self.db.rollback()
            logger.error(f"❌ Error deleting image: {str(e)}")
            raise

    def getImageFile(self, image_id: int, tenant_id: str) -> Dict[str, str]:
        """Get image file information for serving"""
        try:
            image = self.findImageById(image_id, tenant_id)
            
            # Verify file exists
            if not os.path.exists(image.filePath):
                raise TaxonomyNotFoundException("Image file not found on disk")
            
            return {
                "filePath": image.filePath,
                "mimeType": image.mimeType or "application/octet-stream",
                "fileName": image.fileName
            }
            
        except TaxonomyNotFoundException:
            raise
        except Exception as e:
            logger.error(f"❌ Error retrieving image file: {str(e)}")
            raise
