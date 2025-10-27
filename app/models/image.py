from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Index, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.models.base import TenantBaseModel

class Image(TenantBaseModel):
    __tablename__ = "images"
    
    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    imageBatchId = Column(Integer, ForeignKey("image_batches.id", ondelete="SET NULL"), nullable=True)
    plantSpeciesId = Column(Integer, ForeignKey("plant_species.id", ondelete="SET NULL"), nullable=True)
    individualPlantId = Column(Integer, ForeignKey("individual_plants.id", ondelete="SET NULL"), nullable=True)
    diseaseId = Column(Integer, ForeignKey("diseases.id", ondelete="SET NULL"), nullable=True)
    healthAssessmentId = Column(Integer, ForeignKey("health_assessments.id", ondelete="SET NULL"), nullable=True)
    fileName = Column(String, nullable=False)
    filePath = Column(String, nullable=False)
    fileSize = Column(Integer, nullable=True)
    mimeType = Column(String, nullable=True)
    captureDate = Column(DateTime(timezone=True), nullable=True)
    captureLocation = Column(String, nullable=True)
    capturedBy = Column(String, nullable=True)
    processingStatus = Column(String, default="uploaded", nullable=False)
    analysisResults = Column(Text, nullable=True)
    tags = Column(String, nullable=True)
    notes = Column(String, nullable=True)
    createdAt = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updatedAt = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Relationships
    image_batch = relationship("ImageBatch", back_populates="images")
    plant_species = relationship("PlantSpecies", back_populates="images")
    individual_plant = relationship("IndividualPlant", back_populates="images")
    disease = relationship("Disease", back_populates="images")
    health_assessment = relationship("HealthAssessment", back_populates="images")

# Create indexes
__table_args__ = (
    Index('ix_images_image_batch_id', 'imageBatchId'),
    Index('ix_images_plant_species_id', 'plantSpeciesId'),
    Index('ix_images_individual_plant_id', 'individualPlantId'),
    Index('ix_images_disease_id', 'diseaseId'),
    Index('ix_images_health_assessment_id', 'healthAssessmentId'),
)
