import logging
from typing import List, Dict, Any, Optional
from uuid import UUID
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.repositories.health import HealthRepository
from app.models.individual_plant import HealthStatus
from app.schemas.health import (
    CreateHealthAssessmentDto, UpdateHealthAssessmentDto, HealthAssessmentResponse, HealthAssessmentPaginatedResponse,
    CreateObservedSymptomDto, UpdateObservedSymptomDto, ObservedSymptomResponse,
    CreatePlantDiagnosisDto, UpdatePlantDiagnosisDto, PlantDiagnosisResponse, PlantDiagnosisPaginatedResponse
)
from app.utils.exceptions import (
    TaxonomyNotFoundException,
    TaxonomyValidationException
)

logger = logging.getLogger(__name__)


class HealthService:
    def __init__(self, db: Session):
        self.db = db
        self.repository = HealthRepository(db)

    # ==================== HEALTH ASSESSMENT METHODS ====================

    def createAssessment(self, data: CreateHealthAssessmentDto, tenant_id: UUID) -> HealthAssessmentResponse:
        try:
            logger.debug(f"🏥 Creating health assessment with data: {data.model_dump()}")
            
            # Validate plant exists
            if not self.repository.individual_plant_exists(data.plantId, tenant_id):
                raise TaxonomyNotFoundException(f"Plant with ID {data.plantId} not found")
            
            # Prepare assessment data (map plantId to individualPlantId)
            assessment_data = data.model_dump()
            assessment_data['individualPlantId'] = assessment_data.pop('plantId')
            
            # Handle date conversion
            if assessment_data.get('assessmentDate'):
                if isinstance(assessment_data['assessmentDate'], str):
                    assessment_data['assessmentDate'] = datetime.fromisoformat(assessment_data['assessmentDate'].replace('Z', '+00:00'))
            else:
                assessment_data['assessmentDate'] = datetime.now()
            
            assessment = self.repository.create_health_assessment(assessment_data, tenant_id)
            
            logger.info(f"✅ Created health assessment: Plant {assessment.individualPlantId} (ID: {assessment.id})")
            return self._build_assessment_response(assessment)
            
        except Exception as e:
            logger.error(f"❌ Error creating health assessment: {str(e)}")
            raise

    def findAllAssessments(self, params: Optional[Dict[str, Any]], tenant_id: UUID) -> HealthAssessmentPaginatedResponse:
        try:
            skip = params.get('skip', 0) if params else 0
            take = params.get('take', 50) if params else 50
            plant_id = params.get('plantId') if params else None
            
            logger.debug(f"🔍 Fetching assessments - skip: {skip}, take: {take}, plantId: {plant_id}")
            
            data, total = self.repository.get_all_health_assessments(tenant_id, skip, take, plant_id)
            
            assessment_responses = [self._build_assessment_response(assessment) for assessment in data]
            
            page = (skip // take) + 1 if take > 0 else 1
            total_pages = (total + take - 1) // take if take > 0 else 1
            
            logger.info(f"✅ Found {len(assessment_responses)} assessments (total: {total})")
            
            return HealthAssessmentPaginatedResponse(
                data=assessment_responses,
                total=total,
                page=page,
                pageSize=take,
                totalPages=total_pages
            )
        except Exception as e:
            logger.error(f"❌ Error fetching health assessments: {str(e)}")
            raise

    def findAssessmentById(self, assessment_id: int, tenant_id: UUID) -> HealthAssessmentResponse:
        try:
            assessment = self.repository.get_health_assessment_by_id(assessment_id, tenant_id)
            if not assessment:
                raise TaxonomyNotFoundException(f"Health assessment with ID {assessment_id} not found")
            return self._build_assessment_response(assessment, include_relationships=True)
        except Exception as e:
            logger.error(f"❌ Error fetching health assessment {assessment_id}: {str(e)}")
            raise

    def updateAssessment(self, assessment_id: int, data: UpdateHealthAssessmentDto, tenant_id: UUID) -> HealthAssessmentResponse:
        try:
            existing_assessment = self.repository.get_health_assessment_by_id(assessment_id, tenant_id)
            if not existing_assessment:
                raise TaxonomyNotFoundException(f"Health assessment with ID {assessment_id} not found")
            
            update_data = data.model_dump(exclude_unset=True)
            
            # Handle date conversion
            if update_data.get('assessmentDate') and isinstance(update_data['assessmentDate'], str):
                update_data['assessmentDate'] = datetime.fromisoformat(update_data['assessmentDate'].replace('Z', '+00:00'))
            
            assessment = self.repository.update_health_assessment(assessment_id, update_data, tenant_id)
            
            logger.info(f"✅ Updated health assessment ID: {assessment.id}")
            return self._build_assessment_response(assessment)
        except Exception as e:
            logger.error(f"❌ Error updating health assessment {assessment_id}: {str(e)}")
            raise

    def deleteAssessment(self, assessment_id: int, tenant_id: UUID) -> Dict[str, Any]:
        try:
            existing_assessment = self.repository.get_health_assessment_by_id(assessment_id, tenant_id)
            if not existing_assessment:
                raise TaxonomyNotFoundException(f"Health assessment with ID {assessment_id} not found")
            
            success = self.repository.delete_health_assessment(assessment_id, tenant_id)
            if not success:
                raise TaxonomyNotFoundException(f"Health assessment with ID {assessment_id} not found")
            
            logger.info(f"✅ Deleted health assessment ID: {assessment_id}")
            return {"message": "Health assessment deleted successfully"}
        except Exception as e:
            logger.error(f"❌ Error deleting health assessment {assessment_id}: {str(e)}")
            raise

    # ==================== OBSERVED SYMPTOM METHODS ====================

    def createObservedSymptom(self, data: CreateObservedSymptomDto, tenant_id: UUID) -> ObservedSymptomResponse:
        try:
            logger.debug(f"👁️ Creating observed symptom with data: {data.model_dump()}")
            
            # Validate health assessment exists
            if not self.repository.health_assessment_exists(data.healthAssessmentId, tenant_id):
                raise TaxonomyNotFoundException(f"Health assessment with ID {data.healthAssessmentId} not found")
            
            # Validate symptom exists
            if not self.repository.disease_symptom_exists(data.symptomId, tenant_id):
                raise TaxonomyNotFoundException(f"Symptom with ID {data.symptomId} not found")
            
            symptom_data = data.model_dump()
            symptom = self.repository.create_observed_symptom(symptom_data, tenant_id)
            
            logger.info(f"✅ Created observed symptom: Assessment {symptom.healthAssessmentId}, Symptom {symptom.symptomId}")
            return self._build_observed_symptom_response(symptom)
            
        except Exception as e:
            logger.error(f"❌ Error creating observed symptom: {str(e)}")
            raise

    def findObservedSymptomById(self, symptom_id: int, tenant_id: UUID) -> ObservedSymptomResponse:
        try:
            symptom = self.repository.get_observed_symptom_by_id(symptom_id, tenant_id)
            if not symptom:
                raise TaxonomyNotFoundException(f"Observed symptom with ID {symptom_id} not found")
            return self._build_observed_symptom_response(symptom)
        except Exception as e:
            logger.error(f"❌ Error fetching observed symptom {symptom_id}: {str(e)}")
            raise

    def updateObservedSymptom(self, symptom_id: int, data: UpdateObservedSymptomDto, tenant_id: UUID) -> ObservedSymptomResponse:
        try:
            existing_symptom = self.repository.get_observed_symptom_by_id(symptom_id, tenant_id)
            if not existing_symptom:
                raise TaxonomyNotFoundException(f"Observed symptom with ID {symptom_id} not found")
            
            update_data = data.model_dump(exclude_unset=True)
            symptom = self.repository.update_observed_symptom(symptom_id, update_data, tenant_id)
            
            logger.info(f"✅ Updated observed symptom ID: {symptom.id}")
            return self._build_observed_symptom_response(symptom)
        except Exception as e:
            logger.error(f"❌ Error updating observed symptom {symptom_id}: {str(e)}")
            raise

    def deleteObservedSymptom(self, symptom_id: int, tenant_id: UUID) -> Dict[str, Any]:
        try:
            existing_symptom = self.repository.get_observed_symptom_by_id(symptom_id, tenant_id)
            if not existing_symptom:
                raise TaxonomyNotFoundException(f"Observed symptom with ID {symptom_id} not found")
            
            success = self.repository.delete_observed_symptom(symptom_id, tenant_id)
            if not success:
                raise TaxonomyNotFoundException(f"Observed symptom with ID {symptom_id} not found")
            
            logger.info(f"✅ Deleted observed symptom ID: {symptom_id}")
            return {"message": "Observed symptom deleted successfully"}
        except Exception as e:
            logger.error(f"❌ Error deleting observed symptom {symptom_id}: {str(e)}")
            raise

    # ==================== PLANT DIAGNOSIS METHODS ====================

    def createDiagnosis(self, data: CreatePlantDiagnosisDto, tenant_id: UUID) -> PlantDiagnosisResponse:
        try:
            logger.debug(f"🔬 Creating plant diagnosis with data: {data.model_dump()}")
            
            # Validate plant exists
            if not self.repository.individual_plant_exists(data.individualPlantId, tenant_id):
                raise TaxonomyNotFoundException(f"Plant with ID {data.individualPlantId} not found")
            
            # Validate disease exists
            if not self.repository.disease_exists(data.diseaseId, tenant_id):
                raise TaxonomyNotFoundException(f"Disease with ID {data.diseaseId} not found")
            
            # Validate health assessment exists if provided
            if data.healthAssessmentId and not self.repository.health_assessment_exists(data.healthAssessmentId, tenant_id):
                raise TaxonomyNotFoundException(f"Health assessment with ID {data.healthAssessmentId} not found")
            
            diagnosis_data = data.model_dump()
            
            # Handle date conversion
            if diagnosis_data.get('diagnosisDate'):
                if isinstance(diagnosis_data['diagnosisDate'], str):
                    diagnosis_data['diagnosisDate'] = datetime.fromisoformat(diagnosis_data['diagnosisDate'].replace('Z', '+00:00'))
            else:
                diagnosis_data['diagnosisDate'] = datetime.now()
            
            diagnosis = self.repository.create_plant_diagnosis(diagnosis_data, tenant_id)
            
            # Auto-update plant health status to DISEASED (matching NestJS behavior)
            self.repository.update_plant_health_status(diagnosis.individualPlantId, HealthStatus.DISEASED, tenant_id)
            
            logger.info(f"✅ Created plant diagnosis: Plant {diagnosis.individualPlantId}, Disease {diagnosis.diseaseId}")
            logger.info(f"✅ Updated plant health status to DISEASED")
            
            return self._build_diagnosis_response(diagnosis)
            
        except Exception as e:
            logger.error(f"❌ Error creating plant diagnosis: {str(e)}")
            raise

    def findAllDiagnoses(self, params: Optional[Dict[str, Any]], tenant_id: UUID) -> PlantDiagnosisPaginatedResponse:
        try:
            skip = params.get('skip', 0) if params else 0
            take = params.get('take', 50) if params else 50
            plant_id = params.get('plantId') if params else None
            
            logger.debug(f"🔍 Fetching diagnoses - skip: {skip}, take: {take}, plantId: {plant_id}")
            
            data, total = self.repository.get_all_plant_diagnoses(tenant_id, skip, take, plant_id)
            
            diagnosis_responses = [self._build_diagnosis_response(diagnosis) for diagnosis in data]
            
            page = (skip // take) + 1 if take > 0 else 1
            total_pages = (total + take - 1) // take if take > 0 else 1
            
            logger.info(f"✅ Found {len(diagnosis_responses)} diagnoses (total: {total})")
            
            return PlantDiagnosisPaginatedResponse(
                data=diagnosis_responses,
                total=total,
                page=page,
                pageSize=take,
                totalPages=total_pages
            )
        except Exception as e:
            logger.error(f"❌ Error fetching plant diagnoses: {str(e)}")
            raise

    def findDiagnosisById(self, diagnosis_id: int, tenant_id: UUID) -> PlantDiagnosisResponse:
        try:
            diagnosis = self.repository.get_plant_diagnosis_by_id(diagnosis_id, tenant_id)
            if not diagnosis:
                raise TaxonomyNotFoundException(f"Plant diagnosis with ID {diagnosis_id} not found")
            return self._build_diagnosis_response(diagnosis, include_relationships=True)
        except Exception as e:
            logger.error(f"❌ Error fetching plant diagnosis {diagnosis_id}: {str(e)}")
            raise

    def updateDiagnosis(self, diagnosis_id: int, data: UpdatePlantDiagnosisDto, tenant_id: UUID) -> PlantDiagnosisResponse:
        try:
            existing_diagnosis = self.repository.get_plant_diagnosis_by_id(diagnosis_id, tenant_id)
            if not existing_diagnosis:
                raise TaxonomyNotFoundException(f"Plant diagnosis with ID {diagnosis_id} not found")
            
            # Validate health assessment exists if being updated
            if data.healthAssessmentId and not self.repository.health_assessment_exists(data.healthAssessmentId, tenant_id):
                raise TaxonomyNotFoundException(f"Health assessment with ID {data.healthAssessmentId} not found")
            
            update_data = data.model_dump(exclude_unset=True)
            
            # Handle date conversion
            if update_data.get('diagnosisDate') and isinstance(update_data['diagnosisDate'], str):
                update_data['diagnosisDate'] = datetime.fromisoformat(update_data['diagnosisDate'].replace('Z', '+00:00'))
            
            diagnosis = self.repository.update_plant_diagnosis(diagnosis_id, update_data, tenant_id)
            
            logger.info(f"✅ Updated plant diagnosis ID: {diagnosis.id}")
            return self._build_diagnosis_response(diagnosis)
        except Exception as e:
            logger.error(f"❌ Error updating plant diagnosis {diagnosis_id}: {str(e)}")
            raise

    def deleteDiagnosis(self, diagnosis_id: int, tenant_id: UUID) -> Dict[str, Any]:
        try:
            existing_diagnosis = self.repository.get_plant_diagnosis_by_id(diagnosis_id, tenant_id)
            if not existing_diagnosis:
                raise TaxonomyNotFoundException(f"Plant diagnosis with ID {diagnosis_id} not found")
            
            success = self.repository.delete_plant_diagnosis(diagnosis_id, tenant_id)
            if not success:
                raise TaxonomyNotFoundException(f"Plant diagnosis with ID {diagnosis_id} not found")
            
            logger.info(f"✅ Deleted plant diagnosis ID: {diagnosis_id}")
            return {"message": "Plant diagnosis deleted successfully"}
        except Exception as e:
            logger.error(f"❌ Error deleting plant diagnosis {diagnosis_id}: {str(e)}")
            raise

    # ==================== HELPER METHODS ====================

    def _build_assessment_response(self, assessment, include_relationships: bool = False) -> HealthAssessmentResponse:
        """Build HealthAssessmentResponse with relationships"""
        response_data = {
            "id": assessment.id,
            "individualPlantId": assessment.individualPlantId,
            "assessmentDate": assessment.assessmentDate,
            "overallHealth": assessment.overallHealth,
            "growthRate": assessment.growthRate,
            "colorQuality": assessment.colorQuality,
            "structuralIntegrity": assessment.structuralIntegrity,
            "notes": assessment.notes,
            "assessedBy": assessment.assessedBy,
            "createdAt": assessment.createdAt,
            "updatedAt": assessment.updatedAt
        }
        
        # Add plant info if available
        if hasattr(assessment, 'plant') and assessment.plant:
            response_data["plant"] = {
                "id": assessment.plant.id,
                "plantTag": assessment.plant.plantTag,
                "plantName": assessment.plant.plantName,
                "healthStatus": assessment.plant.healthStatus.value if assessment.plant.healthStatus else None,
                "species": {
                    "id": assessment.plant.species.id,
                    "scientificName": assessment.plant.species.scientificName,
                    "commonName": assessment.plant.species.commonName
                } if assessment.plant.species else None
            }
        
        if include_relationships:
            # Add observed symptoms
            if hasattr(assessment, 'observedSymptoms') and assessment.observedSymptoms:
                response_data["observedSymptoms"] = [
                    {
                        "id": obs.id,
                        "symptomId": obs.symptomId,
                        "severity": obs.severity,
                        "location": obs.location,
                        "notes": obs.notes,
                        "symptom": {
                            "id": obs.symptom.id,
                            "symptomName": obs.symptom.symptomName,
                            "affectedPart": obs.symptom.affectedPart
                        } if obs.symptom else None
                    } for obs in assessment.observedSymptoms
                ]
            
            # Add plant diagnoses
            if hasattr(assessment, 'plantDiagnoses') and assessment.plantDiagnoses:
                response_data["plantDiagnoses"] = [
                    {
                        "id": diag.id,
                        "diseaseId": diag.diseaseId,
                        "diagnosisDate": diag.diagnosisDate,
                        "confidence": diag.confidence,
                        "disease": {
                            "id": diag.disease.id,
                            "diseaseName": diag.disease.diseaseName,
                            "diseaseType": diag.disease.diseaseType
                        } if diag.disease else None
                    } for diag in assessment.plantDiagnoses
                ]
        
        return HealthAssessmentResponse(**response_data)

    def _build_observed_symptom_response(self, symptom) -> ObservedSymptomResponse:
        """Build ObservedSymptomResponse with relationships"""
        response_data = {
            "id": symptom.id,
            "healthAssessmentId": symptom.healthAssessmentId,
            "symptomId": symptom.symptomId,
            "severity": symptom.severity,
            "location": symptom.location,
            "notes": symptom.notes,
            "createdAt": symptom.createdAt,
            "updatedAt": symptom.updatedAt
        }
        
        # Add health assessment info if available
        if hasattr(symptom, 'healthAssessment') and symptom.healthAssessment:
            response_data["healthAssessment"] = {
                "id": symptom.healthAssessment.id,
                "assessmentDate": symptom.healthAssessment.assessmentDate,
                "overallHealth": symptom.healthAssessment.overallHealth
            }
        
        # Add symptom info if available
        if hasattr(symptom, 'symptom') and symptom.symptom:
            response_data["symptom"] = {
                "id": symptom.symptom.id,
                "symptomName": symptom.symptom.symptomName,
                "affectedPart": symptom.symptom.affectedPart,
                "visualIndicators": symptom.symptom.visualIndicators
            }
        
        return ObservedSymptomResponse(**response_data)

    def _build_diagnosis_response(self, diagnosis, include_relationships: bool = False) -> PlantDiagnosisResponse:
        """Build PlantDiagnosisResponse with relationships"""
        response_data = {
            "id": diagnosis.id,
            "individualPlantId": diagnosis.individualPlantId,
            "healthAssessmentId": diagnosis.healthAssessmentId,
            "diseaseId": diagnosis.diseaseId,
            "diagnosisDate": diagnosis.diagnosisDate,
            "confidence": diagnosis.confidence,
            "diagnosedBy": diagnosis.diagnosedBy,
            "notes": diagnosis.notes,
            "createdAt": diagnosis.createdAt,
            "updatedAt": diagnosis.updatedAt
        }
        
        # Add plant info if available
        if hasattr(diagnosis, 'plant') and diagnosis.plant:
            response_data["plant"] = {
                "id": diagnosis.plant.id,
                "plantTag": diagnosis.plant.plantTag,
                "plantName": diagnosis.plant.plantName,
                "healthStatus": diagnosis.plant.healthStatus.value if diagnosis.plant.healthStatus else None,
                "species": {
                    "id": diagnosis.plant.species.id,
                    "scientificName": diagnosis.plant.species.scientificName,
                    "commonName": diagnosis.plant.species.commonName
                } if diagnosis.plant.species else None,
                "location": {
                    "id": diagnosis.plant.location.id,
                    "name": diagnosis.plant.location.name
                } if diagnosis.plant.location else None
            }
        
        # Add health assessment info if available
        if hasattr(diagnosis, 'healthAssessment') and diagnosis.healthAssessment:
            response_data["healthAssessment"] = {
                "id": diagnosis.healthAssessment.id,
                "assessmentDate": diagnosis.healthAssessment.assessmentDate,
                "overallHealth": diagnosis.healthAssessment.overallHealth
            }
        
        # Add disease info if available
        if hasattr(diagnosis, 'disease') and diagnosis.disease:
            response_data["disease"] = {
                "id": diagnosis.disease.id,
                "diseaseName": diagnosis.disease.diseaseName,
                "diseaseType": diagnosis.disease.diseaseType,
                "pathogenType": diagnosis.disease.pathogenType,
                "severity": diagnosis.disease.severity,
                "treatment": diagnosis.disease.treatment
            }
        
        return PlantDiagnosisResponse(**response_data)
