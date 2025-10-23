import logging
from typing import List, Dict, Any, Optional
from uuid import UUID
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.repositories.treatment import TreatmentRepository
from app.models.individual_plant import HealthStatus
from app.schemas.treatment import (
    CreateTreatmentTypeDto, UpdateTreatmentTypeDto, TreatmentTypeResponse, TreatmentTypeCount,
    CreateTreatmentDto, UpdateTreatmentDto, TreatmentResponse, TreatmentPaginatedResponse,
    CreatePlantTreatmentDto, UpdatePlantTreatmentDto, PlantTreatmentResponse, PlantTreatmentPaginatedResponse
)
from app.utils.exceptions import (
    TaxonomyNotFoundException,
    TaxonomyValidationException
)

logger = logging.getLogger(__name__)


class TreatmentsService:
    def __init__(self, db: Session):
        self.db = db
        self.repository = TreatmentRepository(db)

    # ==================== TREATMENT TYPE METHODS ====================

    def createType(self, data: CreateTreatmentTypeDto, tenant_id: UUID) -> TreatmentTypeResponse:
        try:
            logger.debug(f"💊 Creating treatment type with data: {data.model_dump()}")
            
            # Validate input data
            if not data.typeName or data.typeName.strip() == '':
                raise TaxonomyValidationException('Type name is required and cannot be empty')
            
            # Check for duplicate type name
            existing_type = self.repository.get_treatment_type_by_name(data.typeName.strip(), tenant_id)
            if existing_type:
                raise TaxonomyValidationException(f"Treatment type with name '{data.typeName}' already exists")
            
            # Clean the data
            type_data = data.model_dump()
            type_data['typeName'] = type_data['typeName'].strip()
            
            treatment_type = self.repository.create_treatment_type(type_data, tenant_id)
            
            logger.info(f"✅ Created treatment type: {treatment_type.typeName} (ID: {treatment_type.id})")
            return self._build_type_response(treatment_type, tenant_id)
            
        except IntegrityError as e:
            logger.error(f"❌ IntegrityError creating treatment type: {str(e)}")
            raise TaxonomyValidationException(f"Treatment type with name '{data.typeName}' already exists")
        except Exception as e:
            logger.error(f"❌ Error creating treatment type: {str(e)}")
            raise

    def findAllTypes(self, tenant_id: UUID) -> List[TreatmentTypeResponse]:
        try:
            types = self.repository.get_all_treatment_types(tenant_id)
            return [self._build_type_response(type_obj, tenant_id) for type_obj in types]
        except Exception as e:
            logger.error(f"❌ Error fetching treatment types: {str(e)}")
            raise

    def findTypeById(self, type_id: int, tenant_id: UUID) -> TreatmentTypeResponse:
        try:
            treatment_type = self.repository.get_treatment_type_by_id(type_id, tenant_id)
            if not treatment_type:
                raise TaxonomyNotFoundException(f"Treatment type with ID {type_id} not found")
            return self._build_type_response(treatment_type, tenant_id, include_treatments=True)
        except Exception as e:
            logger.error(f"❌ Error fetching treatment type {type_id}: {str(e)}")
            raise

    def updateType(self, type_id: int, data: UpdateTreatmentTypeDto, tenant_id: UUID) -> TreatmentTypeResponse:
        try:
            existing_type = self.repository.get_treatment_type_by_id(type_id, tenant_id)
            if not existing_type:
                raise TaxonomyNotFoundException(f"Treatment type with ID {type_id} not found")
            
            # Check if updating to a name that already exists (for another type)
            if data.typeName:
                existing_name_type = self.repository.get_treatment_type_by_name(data.typeName, tenant_id)
                if existing_name_type and existing_name_type.id != type_id:
                    raise TaxonomyValidationException(f"Treatment type with name '{data.typeName}' already exists")
            
            update_data = data.model_dump(exclude_unset=True)
            treatment_type = self.repository.update_treatment_type(type_id, update_data, tenant_id)
            
            logger.info(f"✅ Updated treatment type: {treatment_type.typeName} (ID: {treatment_type.id})")
            return self._build_type_response(treatment_type, tenant_id)
        except Exception as e:
            logger.error(f"❌ Error updating treatment type {type_id}: {str(e)}")
            raise

    def deleteType(self, type_id: int, tenant_id: UUID) -> Dict[str, Any]:
        try:
            existing_type = self.repository.get_treatment_type_by_id(type_id, tenant_id)
            if not existing_type:
                raise TaxonomyNotFoundException(f"Treatment type with ID {type_id} not found")
            
            # Check if type has any treatments
            treatment_count = self.repository.check_treatment_type_has_treatments(type_id, tenant_id)
            if treatment_count > 0:
                raise TaxonomyValidationException(
                    f"Cannot delete treatment type '{existing_type.typeName}' because it has {treatment_count} associated treatments. Please remove these treatments first."
                )
            
            success = self.repository.delete_treatment_type(type_id, tenant_id)
            if not success:
                raise TaxonomyNotFoundException(f"Treatment type with ID {type_id} not found")
            
            logger.info(f"✅ Deleted treatment type ID: {type_id}")
            return {"message": "Treatment type deleted successfully"}
        except Exception as e:
            logger.error(f"❌ Error deleting treatment type {type_id}: {str(e)}")
            raise

    # ==================== TREATMENT METHODS ====================

    def createTreatment(self, data: CreateTreatmentDto, tenant_id: UUID) -> TreatmentResponse:
        try:
            logger.debug(f"🧪 Creating treatment with data: {data.model_dump()}")
            
            # Validate treatment type exists
            if not self.repository.treatment_type_exists(data.treatmentTypeId, tenant_id):
                raise TaxonomyNotFoundException(f"Treatment type with ID {data.treatmentTypeId} not found")
            
            # Check for duplicate treatment name
            existing_treatment = self.repository.get_treatment_by_name(data.treatmentName.strip(), tenant_id)
            if existing_treatment:
                raise TaxonomyValidationException(f"Treatment with name '{data.treatmentName}' already exists")
            
            treatment_data = data.model_dump()
            treatment_data['treatmentName'] = treatment_data['treatmentName'].strip()
            
            treatment = self.repository.create_treatment(treatment_data, tenant_id)
            
            logger.info(f"✅ Created treatment: {treatment.treatmentName} (ID: {treatment.id})")
            return self._build_treatment_response(treatment)
            
        except IntegrityError as e:
            logger.error(f"❌ IntegrityError creating treatment: {str(e)}")
            raise TaxonomyValidationException(f"Treatment with name '{data.treatmentName}' already exists")
        except Exception as e:
            logger.error(f"❌ Error creating treatment: {str(e)}")
            raise

    def findAllTreatments(self, params: Optional[Dict[str, Any]], tenant_id: UUID) -> TreatmentPaginatedResponse:
        try:
            skip = params.get('skip', 0) if params else 0
            take = params.get('take', 50) if params else 50
            type_id = params.get('typeId') if params else None
            
            logger.debug(f"🔍 Fetching treatments - skip: {skip}, take: {take}, typeId: {type_id}")
            
            data, total = self.repository.get_all_treatments(tenant_id, skip, take, type_id)
            
            treatment_responses = [self._build_treatment_response(treatment) for treatment in data]
            
            page = (skip // take) + 1 if take > 0 else 1
            total_pages = (total + take - 1) // take if take > 0 else 1
            
            logger.info(f"✅ Found {len(treatment_responses)} treatments (total: {total})")
            
            return TreatmentPaginatedResponse(
                data=treatment_responses,
                total=total,
                page=page,
                pageSize=take,
                totalPages=total_pages
            )
        except Exception as e:
            logger.error(f"❌ Error fetching treatments: {str(e)}")
            raise

    def findTreatmentById(self, treatment_id: int, tenant_id: UUID) -> TreatmentResponse:
        try:
            treatment = self.repository.get_treatment_by_id(treatment_id, tenant_id)
            if not treatment:
                raise TaxonomyNotFoundException(f"Treatment with ID {treatment_id} not found")
            return self._build_treatment_response(treatment, include_applications=True)
        except Exception as e:
            logger.error(f"❌ Error fetching treatment {treatment_id}: {str(e)}")
            raise

    def updateTreatment(self, treatment_id: int, data: UpdateTreatmentDto, tenant_id: UUID) -> TreatmentResponse:
        try:
            existing_treatment = self.repository.get_treatment_by_id(treatment_id, tenant_id)
            if not existing_treatment:
                raise TaxonomyNotFoundException(f"Treatment with ID {treatment_id} not found")
            
            # Validate treatment type exists if being updated
            if data.treatmentTypeId and not self.repository.treatment_type_exists(data.treatmentTypeId, tenant_id):
                raise TaxonomyNotFoundException(f"Treatment type with ID {data.treatmentTypeId} not found")
            
            # Check if updating to a name that already exists (for another treatment)
            if data.treatmentName:
                existing_name_treatment = self.repository.get_treatment_by_name(data.treatmentName, tenant_id)
                if existing_name_treatment and existing_name_treatment.id != treatment_id:
                    raise TaxonomyValidationException(f"Treatment with name '{data.treatmentName}' already exists")
            
            update_data = data.model_dump(exclude_unset=True)
            treatment = self.repository.update_treatment(treatment_id, update_data, tenant_id)
            
            logger.info(f"✅ Updated treatment: {treatment.treatmentName} (ID: {treatment.id})")
            return self._build_treatment_response(treatment)
        except Exception as e:
            logger.error(f"❌ Error updating treatment {treatment_id}: {str(e)}")
            raise

    def deleteTreatment(self, treatment_id: int, tenant_id: UUID) -> Dict[str, Any]:
        try:
            existing_treatment = self.repository.get_treatment_by_id(treatment_id, tenant_id)
            if not existing_treatment:
                raise TaxonomyNotFoundException(f"Treatment with ID {treatment_id} not found")
            
            # Check if treatment has any applications
            application_count = self.repository.check_treatment_has_applications(treatment_id, tenant_id)
            if application_count > 0:
                raise TaxonomyValidationException(
                    f"Cannot delete treatment '{existing_treatment.treatmentName}' because it has {application_count} plant treatment applications. Please remove these applications first."
                )
            
            success = self.repository.delete_treatment(treatment_id, tenant_id)
            if not success:
                raise TaxonomyNotFoundException(f"Treatment with ID {treatment_id} not found")
            
            logger.info(f"✅ Deleted treatment ID: {treatment_id}")
            return {"message": "Treatment deleted successfully"}
        except Exception as e:
            logger.error(f"❌ Error deleting treatment {treatment_id}: {str(e)}")
            raise

    # ==================== PLANT TREATMENT METHODS ====================

    def createPlantTreatment(self, data: CreatePlantTreatmentDto, tenant_id: UUID) -> PlantTreatmentResponse:
        try:
            logger.debug(f"🌱 Creating plant treatment with data: {data.model_dump()}")
            
            # Validate plant exists
            if not self.repository.individual_plant_exists(data.individualPlantId, tenant_id):
                raise TaxonomyNotFoundException(f"Plant with ID {data.individualPlantId} not found")
            
            # Validate treatment exists
            if not self.repository.treatment_exists(data.treatmentId, tenant_id):
                raise TaxonomyNotFoundException(f"Treatment with ID {data.treatmentId} not found")
            
            # Validate plant diagnosis exists if provided
            if data.plantDiagnosisId and not self.repository.plant_diagnosis_exists(data.plantDiagnosisId, tenant_id):
                raise TaxonomyNotFoundException(f"Plant diagnosis with ID {data.plantDiagnosisId} not found")
            
            plant_treatment_data = data.model_dump()
            
            # Handle date conversion
            if plant_treatment_data.get('startDate'):
                if isinstance(plant_treatment_data['startDate'], str):
                    plant_treatment_data['startDate'] = datetime.fromisoformat(plant_treatment_data['startDate'].replace('Z', '+00:00'))
            else:
                plant_treatment_data['startDate'] = datetime.now()
            
            if plant_treatment_data.get('endDate') and isinstance(plant_treatment_data['endDate'], str):
                plant_treatment_data['endDate'] = datetime.fromisoformat(plant_treatment_data['endDate'].replace('Z', '+00:00'))
            
            plant_treatment = self.repository.create_plant_treatment(plant_treatment_data, tenant_id)
            
            # Auto-update plant health status to RECOVERING (matching NestJS behavior)
            self.repository.update_plant_health_status(plant_treatment.individualPlantId, HealthStatus.RECOVERING, tenant_id)
            
            logger.info(f"✅ Created plant treatment: Plant {plant_treatment.individualPlantId}, Treatment {plant_treatment.treatmentId}")
            logger.info(f"✅ Updated plant health status to RECOVERING")
            
            return self._build_plant_treatment_response(plant_treatment)
            
        except Exception as e:
            logger.error(f"❌ Error creating plant treatment: {str(e)}")
            raise

    def findAllPlantTreatments(self, params: Optional[Dict[str, Any]], tenant_id: UUID) -> PlantTreatmentPaginatedResponse:
        try:
            skip = params.get('skip', 0) if params else 0
            take = params.get('take', 50) if params else 50
            plant_id = params.get('plantId') if params else None
            
            logger.debug(f"🔍 Fetching plant treatments - skip: {skip}, take: {take}, plantId: {plant_id}")
            
            data, total = self.repository.get_all_plant_treatments(tenant_id, skip, take, plant_id)
            
            plant_treatment_responses = [self._build_plant_treatment_response(pt) for pt in data]
            
            page = (skip // take) + 1 if take > 0 else 1
            total_pages = (total + take - 1) // take if take > 0 else 1
            
            logger.info(f"✅ Found {len(plant_treatment_responses)} plant treatments (total: {total})")
            
            return PlantTreatmentPaginatedResponse(
                data=plant_treatment_responses,
                total=total,
                page=page,
                pageSize=take,
                totalPages=total_pages
            )
        except Exception as e:
            logger.error(f"❌ Error fetching plant treatments: {str(e)}")
            raise

    def findPlantTreatmentById(self, plant_treatment_id: int, tenant_id: UUID) -> PlantTreatmentResponse:
        try:
            plant_treatment = self.repository.get_plant_treatment_by_id(plant_treatment_id, tenant_id)
            if not plant_treatment:
                raise TaxonomyNotFoundException(f"Plant treatment with ID {plant_treatment_id} not found")
            return self._build_plant_treatment_response(plant_treatment, include_full_details=True)
        except Exception as e:
            logger.error(f"❌ Error fetching plant treatment {plant_treatment_id}: {str(e)}")
            raise

    def updatePlantTreatment(self, plant_treatment_id: int, data: UpdatePlantTreatmentDto, tenant_id: UUID) -> PlantTreatmentResponse:
        try:
            existing_plant_treatment = self.repository.get_plant_treatment_by_id(plant_treatment_id, tenant_id)
            if not existing_plant_treatment:
                raise TaxonomyNotFoundException(f"Plant treatment with ID {plant_treatment_id} not found")
            
            update_data = data.model_dump(exclude_unset=True)
            
            # Handle date conversion
            if update_data.get('endDate') and isinstance(update_data['endDate'], str):
                update_data['endDate'] = datetime.fromisoformat(update_data['endDate'].replace('Z', '+00:00'))
            
            plant_treatment = self.repository.update_plant_treatment(plant_treatment_id, update_data, tenant_id)
            
            logger.info(f"✅ Updated plant treatment ID: {plant_treatment.id}")
            return self._build_plant_treatment_response(plant_treatment)
        except Exception as e:
            logger.error(f"❌ Error updating plant treatment {plant_treatment_id}: {str(e)}")
            raise

    def deletePlantTreatment(self, plant_treatment_id: int, tenant_id: UUID) -> Dict[str, Any]:
        try:
            existing_plant_treatment = self.repository.get_plant_treatment_by_id(plant_treatment_id, tenant_id)
            if not existing_plant_treatment:
                raise TaxonomyNotFoundException(f"Plant treatment with ID {plant_treatment_id} not found")
            
            success = self.repository.delete_plant_treatment(plant_treatment_id, tenant_id)
            if not success:
                raise TaxonomyNotFoundException(f"Plant treatment with ID {plant_treatment_id} not found")
            
            logger.info(f"✅ Deleted plant treatment ID: {plant_treatment_id}")
            return {"message": "Plant treatment deleted successfully"}
        except Exception as e:
            logger.error(f"❌ Error deleting plant treatment {plant_treatment_id}: {str(e)}")
            raise

    # ==================== HELPER METHODS ====================

    def _build_type_response(self, treatment_type, tenant_id: UUID, include_treatments: bool = False) -> TreatmentTypeResponse:
        """Build TreatmentTypeResponse with proper counts"""
        counts = self.repository.get_treatment_type_counts(treatment_type, tenant_id)
        
        response_data = {
            "id": treatment_type.id,
            "typeName": treatment_type.typeName,
            "category": treatment_type.category,
            "description": treatment_type.description,
            "createdAt": treatment_type.createdAt,
            "updatedAt": treatment_type.updatedAt,
            "_count": TreatmentTypeCount(**counts)
        }
        
        if include_treatments and hasattr(treatment_type, 'treatments') and treatment_type.treatments:
            response_data["treatments"] = [
                {
                    "id": treatment.id,
                    "treatmentName": treatment.treatmentName,
                    "description": treatment.description,
                    "activeIngredient": treatment.activeIngredient
                } for treatment in treatment_type.treatments
            ]
        
        return TreatmentTypeResponse(**response_data)

    def _build_treatment_response(self, treatment, include_applications: bool = False) -> TreatmentResponse:
        """Build TreatmentResponse with relationships"""
        response_data = {
            "id": treatment.id,
            "treatmentTypeId": treatment.treatmentTypeId,
            "treatmentName": treatment.treatmentName,
            "description": treatment.description,
            "activeIngredient": treatment.activeIngredient,
            "dosage": treatment.dosage,
            "applicationMethod": treatment.applicationMethod,
            "frequency": treatment.frequency,
            "precautions": treatment.precautions,
            "createdAt": treatment.createdAt,
            "updatedAt": treatment.updatedAt
        }
        
        # Add treatment type info if available
        if hasattr(treatment, 'treatmentType') and treatment.treatmentType:
            response_data["treatmentType"] = {
                "id": treatment.treatmentType.id,
                "typeName": treatment.treatmentType.typeName,
                "category": treatment.treatmentType.category
            }
        
        if include_applications and hasattr(treatment, 'plantTreatments') and treatment.plantTreatments:
            response_data["plantTreatments"] = [
                {
                    "id": pt.id,
                    "individualPlantId": pt.individualPlantId,
                    "startDate": pt.startDate,
                    "endDate": pt.endDate,
                    "effectiveness": pt.effectiveness,
                    "plant": {
                        "id": pt.plant.id,
                        "plantTag": pt.plant.plantTag,
                        "plantName": pt.plant.plantName,
                        "species": {
                            "scientificName": pt.plant.species.scientificName
                        } if pt.plant.species else None
                    } if pt.plant else None
                } for pt in treatment.plantTreatments
            ]
        
        return TreatmentResponse(**response_data)

    def _build_plant_treatment_response(self, plant_treatment, include_full_details: bool = False) -> PlantTreatmentResponse:
        """Build PlantTreatmentResponse with relationships"""
        response_data = {
            "id": plant_treatment.id,
            "individualPlantId": plant_treatment.individualPlantId,
            "plantDiagnosisId": plant_treatment.plantDiagnosisId,
            "treatmentId": plant_treatment.treatmentId,
            "startDate": plant_treatment.startDate,
            "endDate": plant_treatment.endDate,
            "dosageApplied": plant_treatment.dosageApplied,
            "frequency": plant_treatment.frequency,
            "administeredBy": plant_treatment.administeredBy,
            "effectiveness": plant_treatment.effectiveness,
            "notes": plant_treatment.notes,
            "createdAt": plant_treatment.createdAt,
            "updatedAt": plant_treatment.updatedAt
        }
        
        # Add plant info if available
        if hasattr(plant_treatment, 'plant') and plant_treatment.plant:
            response_data["plant"] = {
                "id": plant_treatment.plant.id,
                "plantTag": plant_treatment.plant.plantTag,
                "plantName": plant_treatment.plant.plantName,
                "healthStatus": plant_treatment.plant.healthStatus.value if plant_treatment.plant.healthStatus else None,
                "species": {
                    "id": plant_treatment.plant.species.id,
                    "scientificName": plant_treatment.plant.species.scientificName,
                    "commonName": plant_treatment.plant.species.commonName
                } if plant_treatment.plant.species else None
            }
            
            if include_full_details and hasattr(plant_treatment.plant, 'location') and plant_treatment.plant.location:
                response_data["plant"]["location"] = {
                    "id": plant_treatment.plant.location.id,
                    "name": plant_treatment.plant.location.name
                }
        
        # Add treatment info if available
        if hasattr(plant_treatment, 'treatment') and plant_treatment.treatment:
            response_data["treatment"] = {
                "id": plant_treatment.treatment.id,
                "treatmentName": plant_treatment.treatment.treatmentName,
                "activeIngredient": plant_treatment.treatment.activeIngredient,
                "dosage": plant_treatment.treatment.dosage,
                "applicationMethod": plant_treatment.treatment.applicationMethod,
                "treatmentType": {
                    "id": plant_treatment.treatment.treatmentType.id,
                    "typeName": plant_treatment.treatment.treatmentType.typeName,
                    "category": plant_treatment.treatment.treatmentType.category
                } if plant_treatment.treatment.treatmentType else None
            }
        
        # Add plant diagnosis info if available
        if hasattr(plant_treatment, 'plantDiagnosis') and plant_treatment.plantDiagnosis:
            response_data["plantDiagnosis"] = {
                "id": plant_treatment.plantDiagnosis.id,
                "diagnosisDate": plant_treatment.plantDiagnosis.diagnosisDate,
                "confidence": plant_treatment.plantDiagnosis.confidence,
                "disease": {
                    "id": plant_treatment.plantDiagnosis.disease.id,
                    "diseaseName": plant_treatment.plantDiagnosis.disease.diseaseName,
                    "diseaseType": plant_treatment.plantDiagnosis.disease.diseaseType
                } if plant_treatment.plantDiagnosis.disease else None
            }
        
        return PlantTreatmentResponse(**response_data)
