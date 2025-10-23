import logging
from typing import List, Dict, Any, Optional
from uuid import UUID
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.repositories.disease import DiseaseRepository
from app.schemas.disease import (
    CreateDiseaseDto, UpdateDiseaseDto, DiseaseResponse, DiseaseCount, DiseasePaginatedResponse,
    CreateDiseaseSymptomDto, UpdateDiseaseSymptomDto, DiseaseSymptomResponse, DiseaseSymptomCount,
    CreateDiseaseSymptomRelationshipDto, UpdateDiseaseSymptomRelationshipDto, DiseaseSymptomRelationshipResponse,
    CreatePlantDiseaseSusceptibilityDto, UpdatePlantDiseaseSusceptibilityDto, PlantDiseaseSusceptibilityResponse
)
from app.utils.exceptions import (
    TaxonomyNotFoundException,
    TaxonomyValidationException
)

logger = logging.getLogger(__name__)


class DiseasesService:
    def __init__(self, db: Session):
        self.db = db
        self.repository = DiseaseRepository(db)

    # ==================== DISEASE METHODS ====================

    def createDisease(self, data: CreateDiseaseDto, tenant_id: UUID) -> DiseaseResponse:
        try:
            logger.debug(f"🦠 Creating disease with data: {data.model_dump()}")
            
            # Validate input data
            if not data.diseaseName or data.diseaseName.strip() == '':
                raise TaxonomyValidationException('Disease name is required and cannot be empty')
            
            # Check for duplicate disease name
            existing_disease = self.repository.get_disease_by_name(data.diseaseName.strip(), tenant_id)
            if existing_disease:
                raise TaxonomyValidationException(f"Disease with name '{data.diseaseName}' already exists")
            
            # Clean the data
            disease_data = data.model_dump()
            disease_data['diseaseName'] = disease_data['diseaseName'].strip()
            
            disease = self.repository.create_disease(disease_data, tenant_id)
            
            logger.info(f"✅ Created disease: {disease.diseaseName} (ID: {disease.id})")
            return self._build_disease_response(disease, tenant_id)
            
        except IntegrityError as e:
            logger.error(f"❌ IntegrityError creating disease: {str(e)}")
            raise TaxonomyValidationException(f"Disease with name '{data.diseaseName}' already exists")
        except Exception as e:
            logger.error(f"❌ Error creating disease: {str(e)}")
            raise

    def findAllDiseases(self, params: Optional[Dict[str, Any]], tenant_id: UUID) -> DiseasePaginatedResponse:
        try:
            skip = params.get('skip', 0) if params else 0
            take = params.get('take', 50) if params else 50
            search = params.get('search') if params else None
            
            logger.debug(f"🔍 Fetching diseases - skip: {skip}, take: {take}, search: {search}")
            
            data, total = self.repository.get_all_diseases(tenant_id, skip, take, search)
            
            disease_responses = [self._build_disease_response(disease, tenant_id) for disease in data]
            
            page = (skip // take) + 1 if take > 0 else 1
            total_pages = (total + take - 1) // take if take > 0 else 1
            
            logger.info(f"✅ Found {len(disease_responses)} diseases (total: {total})")
            
            return DiseasePaginatedResponse(
                data=disease_responses,
                total=total,
                page=page,
                pageSize=take,
                totalPages=total_pages
            )
        except Exception as e:
            logger.error(f"❌ Error fetching diseases: {str(e)}")
            raise

    def findDiseaseById(self, disease_id: int, tenant_id: UUID) -> DiseaseResponse:
        try:
            disease = self.repository.get_disease_by_id(disease_id, tenant_id)
            if not disease:
                raise TaxonomyNotFoundException(f"Disease with ID {disease_id} not found")
            return self._build_disease_response(disease, tenant_id, include_relationships=True)
        except Exception as e:
            logger.error(f"❌ Error fetching disease {disease_id}: {str(e)}")
            raise

    def updateDisease(self, disease_id: int, data: UpdateDiseaseDto, tenant_id: UUID) -> DiseaseResponse:
        try:
            existing_disease = self.repository.get_disease_by_id(disease_id, tenant_id)
            if not existing_disease:
                raise TaxonomyNotFoundException(f"Disease with ID {disease_id} not found")
            
            # Check if updating to a name that already exists (for another disease)
            if data.diseaseName:
                existing_name_disease = self.repository.get_disease_by_name(data.diseaseName, tenant_id)
                if existing_name_disease and existing_name_disease.id != disease_id:
                    raise TaxonomyValidationException(f"Disease with name '{data.diseaseName}' already exists")
            
            update_data = data.model_dump(exclude_unset=True)
            disease = self.repository.update_disease(disease_id, update_data, tenant_id)
            
            logger.info(f"✅ Updated disease: {disease.diseaseName} (ID: {disease.id})")
            return self._build_disease_response(disease, tenant_id)
        except Exception as e:
            logger.error(f"❌ Error updating disease {disease_id}: {str(e)}")
            raise

    def deleteDisease(self, disease_id: int, tenant_id: UUID) -> Dict[str, Any]:
        try:
            existing_disease = self.repository.get_disease_by_id(disease_id, tenant_id)
            if not existing_disease:
                raise TaxonomyNotFoundException(f"Disease with ID {disease_id} not found")
            
            # Check if disease has any diagnoses
            diagnosis_count = self.repository.check_disease_has_diagnoses(disease_id, tenant_id)
            if diagnosis_count > 0:
                raise TaxonomyValidationException(
                    f"Cannot delete disease '{existing_disease.diseaseName}' because it has {diagnosis_count} associated diagnosis records. Please remove or reassign these records first."
                )
            
            success = self.repository.delete_disease(disease_id, tenant_id)
            if not success:
                raise TaxonomyNotFoundException(f"Disease with ID {disease_id} not found")
            
            logger.info(f"✅ Deleted disease ID: {disease_id}")
            return {"message": "Disease deleted successfully"}
        except Exception as e:
            logger.error(f"❌ Error deleting disease {disease_id}: {str(e)}")
            raise

    # ==================== SYMPTOM METHODS ====================

    def createSymptom(self, data: CreateDiseaseSymptomDto, tenant_id: UUID) -> DiseaseSymptomResponse:
        try:
            logger.debug(f"🔬 Creating symptom with data: {data.model_dump()}")
            
            # Check for duplicate symptom name
            existing_symptom = self.repository.get_symptom_by_name(data.symptomName.strip(), tenant_id)
            if existing_symptom:
                raise TaxonomyValidationException(f"Symptom with name '{data.symptomName}' already exists")
            
            symptom_data = data.model_dump()
            symptom_data['symptomName'] = symptom_data['symptomName'].strip()
            
            symptom = self.repository.create_disease_symptom(symptom_data, tenant_id)
            
            logger.info(f"✅ Created symptom: {symptom.symptomName} (ID: {symptom.id})")
            return self._build_symptom_response(symptom, tenant_id)
            
        except IntegrityError as e:
            logger.error(f"❌ IntegrityError creating symptom: {str(e)}")
            raise TaxonomyValidationException(f"Symptom with name '{data.symptomName}' already exists")
        except Exception as e:
            logger.error(f"❌ Error creating symptom: {str(e)}")
            raise

    def findAllSymptoms(self, tenant_id: UUID) -> List[DiseaseSymptomResponse]:
        try:
            symptoms = self.repository.get_all_symptoms(tenant_id)
            return [self._build_symptom_response(symptom, tenant_id) for symptom in symptoms]
        except Exception as e:
            logger.error(f"❌ Error fetching symptoms: {str(e)}")
            raise

    def findSymptomById(self, symptom_id: int, tenant_id: UUID) -> DiseaseSymptomResponse:
        try:
            symptom = self.repository.get_symptom_by_id(symptom_id, tenant_id)
            if not symptom:
                raise TaxonomyNotFoundException(f"Symptom with ID {symptom_id} not found")
            return self._build_symptom_response(symptom, tenant_id, include_relationships=True)
        except Exception as e:
            logger.error(f"❌ Error fetching symptom {symptom_id}: {str(e)}")
            raise

    def updateSymptom(self, symptom_id: int, data: UpdateDiseaseSymptomDto, tenant_id: UUID) -> DiseaseSymptomResponse:
        try:
            existing_symptom = self.repository.get_symptom_by_id(symptom_id, tenant_id)
            if not existing_symptom:
                raise TaxonomyNotFoundException(f"Symptom with ID {symptom_id} not found")
            
            # Check if updating to a name that already exists (for another symptom)
            if data.symptomName:
                existing_name_symptom = self.repository.get_symptom_by_name(data.symptomName, tenant_id)
                if existing_name_symptom and existing_name_symptom.id != symptom_id:
                    raise TaxonomyValidationException(f"Symptom with name '{data.symptomName}' already exists")
            
            update_data = data.model_dump(exclude_unset=True)
            symptom = self.repository.update_symptom(symptom_id, update_data, tenant_id)
            
            logger.info(f"✅ Updated symptom: {symptom.symptomName} (ID: {symptom.id})")
            return self._build_symptom_response(symptom, tenant_id)
        except Exception as e:
            logger.error(f"❌ Error updating symptom {symptom_id}: {str(e)}")
            raise

    def deleteSymptom(self, symptom_id: int, tenant_id: UUID) -> Dict[str, Any]:
        try:
            existing_symptom = self.repository.get_symptom_by_id(symptom_id, tenant_id)
            if not existing_symptom:
                raise TaxonomyNotFoundException(f"Symptom with ID {symptom_id} not found")
            
            # Check if symptom has any observed symptoms
            observed_count = self.repository.check_symptom_has_observations(symptom_id, tenant_id)
            if observed_count > 0:
                raise TaxonomyValidationException(
                    f"Cannot delete symptom '{existing_symptom.symptomName}' because it has {observed_count} observed symptom records. Please remove these records first."
                )
            
            success = self.repository.delete_symptom(symptom_id, tenant_id)
            if not success:
                raise TaxonomyNotFoundException(f"Symptom with ID {symptom_id} not found")
            
            logger.info(f"✅ Deleted symptom ID: {symptom_id}")
            return {"message": "Symptom deleted successfully"}
        except Exception as e:
            logger.error(f"❌ Error deleting symptom {symptom_id}: {str(e)}")
            raise

    # ==================== RELATIONSHIP METHODS ====================

    def createRelationship(self, data: CreateDiseaseSymptomRelationshipDto, tenant_id: UUID) -> DiseaseSymptomRelationshipResponse:
        try:
            logger.debug(f"🔗 Creating relationship with data: {data.model_dump()}")
            
            # Validate disease exists
            if not self.repository.disease_exists(data.diseaseId, tenant_id):
                raise TaxonomyNotFoundException(f"Disease with ID {data.diseaseId} not found")
            
            # Validate symptom exists
            if not self.repository.symptom_exists(data.symptomId, tenant_id):
                raise TaxonomyNotFoundException(f"Symptom with ID {data.symptomId} not found")
            
            # Check if relationship already exists
            existing_relationship = self.repository.get_existing_relationship(data.diseaseId, data.symptomId, tenant_id)
            if existing_relationship:
                raise TaxonomyValidationException(
                    f"Relationship between disease ID {data.diseaseId} and symptom ID {data.symptomId} already exists"
                )
            
            relationship_data = data.model_dump()
            relationship = self.repository.create_disease_symptom_relationship(relationship_data, tenant_id)
            
            logger.info(f"✅ Created relationship: Disease {relationship.diseaseId} - Symptom {relationship.symptomId}")
            return self._build_relationship_response(relationship)
            
        except IntegrityError as e:
            logger.error(f"❌ IntegrityError creating relationship: {str(e)}")
            raise TaxonomyValidationException(f"Relationship between disease and symptom already exists")
        except Exception as e:
            logger.error(f"❌ Error creating relationship: {str(e)}")
            raise

    def findRelationshipById(self, relationship_id: int, tenant_id: UUID) -> DiseaseSymptomRelationshipResponse:
        try:
            relationship = self.repository.get_relationship_by_id(relationship_id, tenant_id)
            if not relationship:
                raise TaxonomyNotFoundException(f"Disease-symptom relationship with ID {relationship_id} not found")
            return self._build_relationship_response(relationship)
        except Exception as e:
            logger.error(f"❌ Error fetching relationship {relationship_id}: {str(e)}")
            raise

    def updateRelationship(self, relationship_id: int, data: UpdateDiseaseSymptomRelationshipDto, tenant_id: UUID) -> DiseaseSymptomRelationshipResponse:
        try:
            existing_relationship = self.repository.get_relationship_by_id(relationship_id, tenant_id)
            if not existing_relationship:
                raise TaxonomyNotFoundException(f"Disease-symptom relationship with ID {relationship_id} not found")
            
            update_data = data.model_dump(exclude_unset=True)
            relationship = self.repository.update_relationship(relationship_id, update_data, tenant_id)
            
            logger.info(f"✅ Updated relationship ID: {relationship.id}")
            return self._build_relationship_response(relationship)
        except Exception as e:
            logger.error(f"❌ Error updating relationship {relationship_id}: {str(e)}")
            raise

    def deleteRelationship(self, relationship_id: int, tenant_id: UUID) -> Dict[str, Any]:
        try:
            existing_relationship = self.repository.get_relationship_by_id(relationship_id, tenant_id)
            if not existing_relationship:
                raise TaxonomyNotFoundException(f"Disease-symptom relationship with ID {relationship_id} not found")
            
            success = self.repository.delete_relationship(relationship_id, tenant_id)
            if not success:
                raise TaxonomyNotFoundException(f"Disease-symptom relationship with ID {relationship_id} not found")
            
            logger.info(f"✅ Deleted relationship ID: {relationship_id}")
            return {"message": "Disease-symptom relationship deleted successfully"}
        except Exception as e:
            logger.error(f"❌ Error deleting relationship {relationship_id}: {str(e)}")
            raise

    # ==================== SUSCEPTIBILITY METHODS ====================

    def createSusceptibility(self, data: CreatePlantDiseaseSusceptibilityDto, tenant_id: UUID) -> PlantDiseaseSusceptibilityResponse:
        try:
            logger.debug(f"🌱 Creating susceptibility with data: {data.model_dump()}")
            
            # Validate plant species exists
            if not self.repository.plant_species_exists(data.plantSpeciesId, tenant_id):
                raise TaxonomyNotFoundException(f"Plant species with ID {data.plantSpeciesId} not found")
            
            # Validate disease exists
            if not self.repository.disease_exists(data.diseaseId, tenant_id):
                raise TaxonomyNotFoundException(f"Disease with ID {data.diseaseId} not found")
            
            # Check if susceptibility already exists
            existing_susceptibility = self.repository.get_existing_susceptibility(data.plantSpeciesId, data.diseaseId, tenant_id)
            if existing_susceptibility:
                raise TaxonomyValidationException(
                    f"Susceptibility record for species ID {data.plantSpeciesId} and disease ID {data.diseaseId} already exists"
                )
            
            susceptibility_data = data.model_dump()
            susceptibility = self.repository.create_susceptibility(susceptibility_data, tenant_id)
            
            logger.info(f"✅ Created susceptibility: Species {susceptibility.plantSpeciesId} - Disease {susceptibility.diseaseId}")
            return self._build_susceptibility_response(susceptibility)
            
        except IntegrityError as e:
            logger.error(f"❌ IntegrityError creating susceptibility: {str(e)}")
            raise TaxonomyValidationException(f"Susceptibility record already exists for this species and disease combination")
        except Exception as e:
            logger.error(f"❌ Error creating susceptibility: {str(e)}")
            raise

    def findSusceptibilitiesBySpecies(self, species_id: int, tenant_id: UUID) -> List[PlantDiseaseSusceptibilityResponse]:
        try:
            susceptibilities = self.repository.get_susceptibilities_by_species(species_id, tenant_id)
            return [self._build_susceptibility_response(susceptibility) for susceptibility in susceptibilities]
        except Exception as e:
            logger.error(f"❌ Error fetching susceptibilities for species {species_id}: {str(e)}")
            raise

    def findSusceptibilityById(self, susceptibility_id: int, tenant_id: UUID) -> PlantDiseaseSusceptibilityResponse:
        try:
            susceptibility = self.repository.get_susceptibility_by_id(susceptibility_id, tenant_id)
            if not susceptibility:
                raise TaxonomyNotFoundException(f"Disease susceptibility with ID {susceptibility_id} not found")
            return self._build_susceptibility_response(susceptibility)
        except Exception as e:
            logger.error(f"❌ Error fetching susceptibility {susceptibility_id}: {str(e)}")
            raise

    def updateSusceptibility(self, susceptibility_id: int, data: UpdatePlantDiseaseSusceptibilityDto, tenant_id: UUID) -> PlantDiseaseSusceptibilityResponse:
        try:
            existing_susceptibility = self.repository.get_susceptibility_by_id(susceptibility_id, tenant_id)
            if not existing_susceptibility:
                raise TaxonomyNotFoundException(f"Disease susceptibility with ID {susceptibility_id} not found")
            
            # Validate species and disease if being updated
            if data.plantSpeciesId and not self.repository.plant_species_exists(data.plantSpeciesId, tenant_id):
                raise TaxonomyNotFoundException(f"Plant species with ID {data.plantSpeciesId} not found")
            
            if data.diseaseId and not self.repository.disease_exists(data.diseaseId, tenant_id):
                raise TaxonomyNotFoundException(f"Disease with ID {data.diseaseId} not found")
            
            # Check for duplicate if changing species or disease
            if data.plantSpeciesId or data.diseaseId:
                new_species_id = data.plantSpeciesId or existing_susceptibility.plantSpeciesId
                new_disease_id = data.diseaseId or existing_susceptibility.diseaseId
                
                existing_duplicate = self.repository.get_existing_susceptibility(new_species_id, new_disease_id, tenant_id)
                if existing_duplicate and existing_duplicate.id != susceptibility_id:
                    raise TaxonomyValidationException(
                        "A susceptibility record with this species and disease combination already exists"
                    )
            
            update_data = data.model_dump(exclude_unset=True)
            susceptibility = self.repository.update_susceptibility(susceptibility_id, update_data, tenant_id)
            
            logger.info(f"✅ Updated susceptibility ID: {susceptibility.id}")
            return self._build_susceptibility_response(susceptibility)
        except Exception as e:
            logger.error(f"❌ Error updating susceptibility {susceptibility_id}: {str(e)}")
            raise

    def deleteSusceptibility(self, susceptibility_id: int, tenant_id: UUID) -> Dict[str, Any]:
        try:
            existing_susceptibility = self.repository.get_susceptibility_by_id(susceptibility_id, tenant_id)
            if not existing_susceptibility:
                raise TaxonomyNotFoundException(f"Disease susceptibility with ID {susceptibility_id} not found")
            
            success = self.repository.delete_susceptibility(susceptibility_id, tenant_id)
            if not success:
                raise TaxonomyNotFoundException(f"Disease susceptibility with ID {susceptibility_id} not found")
            
            logger.info(f"✅ Deleted susceptibility ID: {susceptibility_id}")
            return {"message": "Disease susceptibility deleted successfully"}
        except Exception as e:
            logger.error(f"❌ Error deleting susceptibility {susceptibility_id}: {str(e)}")
            raise

    # ==================== HELPER METHODS ====================

    def _build_disease_response(self, disease, tenant_id: UUID, include_relationships: bool = False) -> DiseaseResponse:
        """Build DiseaseResponse with proper counts"""
        counts = self.repository.get_disease_counts(disease, tenant_id)
        
        response_data = {
            "id": disease.id,
            "diseaseName": disease.diseaseName,
            "diseaseType": disease.diseaseType,
            "pathogenType": disease.pathogenType,
            "description": disease.description,
            "transmissionMode": disease.transmissionMode,
            "severity": disease.severity,
            "treatment": disease.treatment,
            "createdAt": disease.createdAt,
            "updatedAt": disease.updatedAt,
            "_count": DiseaseCount(**counts)
        }
        
        if include_relationships:
            if hasattr(disease, 'symptoms') and disease.symptoms:
                response_data["symptoms"] = [
                    {
                        "id": rel.id,
                        "symptomId": rel.symptomId,
                        "typicalSeverity": rel.typicalSeverity,
                        "progressionStage": rel.progressionStage,
                        "symptom": {
                            "id": rel.symptom.id,
                            "symptomName": rel.symptom.symptomName,
                            "affectedPart": rel.symptom.affectedPart
                        } if rel.symptom else None
                    } for rel in disease.symptoms
                ]
            
            if hasattr(disease, 'susceptibilities') and disease.susceptibilities:
                response_data["susceptibilities"] = [
                    {
                        "id": susc.id,
                        "plantSpeciesId": susc.plantSpeciesId,
                        "susceptibilityLevel": susc.susceptibilityLevel,
                        "species": {
                            "id": susc.species.id,
                            "scientificName": susc.species.scientificName,
                            "commonName": susc.species.commonName
                        } if susc.species else None
                    } for susc in disease.susceptibilities
                ]
        
        return DiseaseResponse(**response_data)

    def _build_symptom_response(self, symptom, tenant_id: UUID, include_relationships: bool = False) -> DiseaseSymptomResponse:
        """Build DiseaseSymptomResponse with proper counts"""
        counts = self.repository.get_symptom_counts(symptom, tenant_id)
        
        response_data = {
            "id": symptom.id,
            "symptomName": symptom.symptomName,
            "description": symptom.description,
            "affectedPart": symptom.affectedPart,
            "visualIndicators": symptom.visualIndicators,
            "createdAt": symptom.createdAt,
            "updatedAt": symptom.updatedAt,
            "_count": DiseaseSymptomCount(**counts)
        }
        
        if include_relationships and hasattr(symptom, 'diseaseRelationships') and symptom.diseaseRelationships:
            response_data["diseaseRelationships"] = [
                {
                    "id": rel.id,
                    "diseaseId": rel.diseaseId,
                    "typicalSeverity": rel.typicalSeverity,
                    "progressionStage": rel.progressionStage,
                    "disease": {
                        "id": rel.disease.id,
                        "diseaseName": rel.disease.diseaseName,
                        "diseaseType": rel.disease.diseaseType
                    } if rel.disease else None
                } for rel in symptom.diseaseRelationships
            ]
        
        return DiseaseSymptomResponse(**response_data)

    def _build_relationship_response(self, relationship) -> DiseaseSymptomRelationshipResponse:
        """Build DiseaseSymptomRelationshipResponse with relationships"""
        response_data = {
            "id": relationship.id,
            "diseaseId": relationship.diseaseId,
            "symptomId": relationship.symptomId,
            "typicalSeverity": relationship.typicalSeverity,
            "progressionStage": relationship.progressionStage,
            "createdAt": relationship.createdAt,
            "updatedAt": relationship.updatedAt
        }
        
        # Add disease info if available
        if hasattr(relationship, 'disease') and relationship.disease:
            response_data["disease"] = {
                "id": relationship.disease.id,
                "diseaseName": relationship.disease.diseaseName,
                "diseaseType": relationship.disease.diseaseType,
                "pathogenType": relationship.disease.pathogenType
            }
        
        # Add symptom info if available
        if hasattr(relationship, 'symptom') and relationship.symptom:
            response_data["symptom"] = {
                "id": relationship.symptom.id,
                "symptomName": relationship.symptom.symptomName,
                "affectedPart": relationship.symptom.affectedPart,
                "visualIndicators": relationship.symptom.visualIndicators
            }
        
        return DiseaseSymptomRelationshipResponse(**response_data)

    def _build_susceptibility_response(self, susceptibility) -> PlantDiseaseSusceptibilityResponse:
        """Build PlantDiseaseSusceptibilityResponse with relationships"""
        response_data = {
            "id": susceptibility.id,
            "plantSpeciesId": susceptibility.plantSpeciesId,
            "diseaseId": susceptibility.diseaseId,
            "susceptibilityLevel": susceptibility.susceptibilityLevel,
            "conditions": susceptibility.conditions,
            "notes": susceptibility.notes,
            "createdAt": susceptibility.createdAt,
            "updatedAt": susceptibility.updatedAt
        }
        
        # Add species info if available
        if hasattr(susceptibility, 'species') and susceptibility.species:
            response_data["species"] = {
                "id": susceptibility.species.id,
                "scientificName": susceptibility.species.scientificName,
                "commonName": susceptibility.species.commonName
            }
        
        # Add disease info if available
        if hasattr(susceptibility, 'disease') and susceptibility.disease:
            response_data["disease"] = {
                "id": susceptibility.disease.id,
                "diseaseName": susceptibility.disease.diseaseName,
                "diseaseType": susceptibility.disease.diseaseType,
                "pathogenType": susceptibility.disease.pathogenType
            }
        
        return PlantDiseaseSusceptibilityResponse(**response_data)
