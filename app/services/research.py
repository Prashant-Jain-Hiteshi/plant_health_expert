import logging
from typing import List, Dict, Any, Optional
from uuid import UUID
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.repositories.research import ResearchRepository
from app.schemas.research import (
    CreateResearchStudyDto, UpdateResearchStudyDto, ResearchStudyResponse, ResearchStudyPaginatedResponse, ResearchStudyCount,
    CreateStudyParticipantDto, UpdateStudyParticipantDto, StudyParticipantResponse,
    CreateResearchFindingDto, UpdateResearchFindingDto, ResearchFindingResponse
)
from app.utils.exceptions import (
    TaxonomyNotFoundException,
    TaxonomyValidationException
)

logger = logging.getLogger(__name__)


class ResearchService:
    def __init__(self, db: Session):
        self.db = db
        self.repository = ResearchRepository(db)

    # ==================== RESEARCH STUDY METHODS ====================

    def createStudy(self, data: CreateResearchStudyDto, tenant_id: UUID) -> ResearchStudyResponse:
        try:
            logger.debug(f"🔬 Creating research study with data: {data.model_dump()}")
            
            # Validate input data
            if not data.studyName or data.studyName.strip() == '':
                raise TaxonomyValidationException('Study name is required and cannot be empty')
            
            # Check for duplicate study name
            existing_study = self.repository.get_research_study_by_name(data.studyName.strip(), tenant_id)
            if existing_study:
                raise TaxonomyValidationException(f"Research study with name '{data.studyName}' already exists")
            
            # Prepare study data
            study_data = data.model_dump()
            study_data['studyName'] = study_data['studyName'].strip()
            
            # Handle date conversion
            if isinstance(study_data['startDate'], str):
                study_data['startDate'] = datetime.fromisoformat(study_data['startDate'].replace('Z', '+00:00'))
            
            if study_data.get('endDate') and isinstance(study_data['endDate'], str):
                study_data['endDate'] = datetime.fromisoformat(study_data['endDate'].replace('Z', '+00:00'))
            
            research_study = self.repository.create_research_study(study_data, tenant_id)
            
            logger.info(f"✅ Created research study: {research_study.studyName} (ID: {research_study.id})")
            return self._build_study_response(research_study, tenant_id)
            
        except IntegrityError as e:
            logger.error(f"❌ IntegrityError creating research study: {str(e)}")
            raise TaxonomyValidationException(f"Research study with name '{data.studyName}' already exists")
        except Exception as e:
            logger.error(f"❌ Error creating research study: {str(e)}")
            raise

    def findAllStudies(self, params: Optional[Dict[str, Any]], tenant_id: UUID) -> ResearchStudyPaginatedResponse:
        try:
            skip = params.get('skip', 0) if params else 0
            take = params.get('take', 50) if params else 50
            search = params.get('search') if params else None
            
            logger.debug(f"🔍 Fetching research studies - skip: {skip}, take: {take}, search: {search}")
            
            data, total = self.repository.get_all_research_studies(tenant_id, skip, take, search)
            
            study_responses = [self._build_study_response(study, tenant_id) for study in data]
            
            page = (skip // take) + 1 if take > 0 else 1
            total_pages = (total + take - 1) // take if take > 0 else 1
            
            logger.info(f"✅ Found {len(study_responses)} research studies (total: {total})")
            
            return ResearchStudyPaginatedResponse(
                data=study_responses,
                total=total,
                page=page,
                pageSize=take,
                totalPages=total_pages
            )
        except Exception as e:
            logger.error(f"❌ Error fetching research studies: {str(e)}")
            raise

    def findStudyById(self, study_id: int, tenant_id: UUID) -> ResearchStudyResponse:
        try:
            research_study = self.repository.get_research_study_by_id(study_id, tenant_id)
            if not research_study:
                raise TaxonomyNotFoundException(f"Research study with ID {study_id} not found")
            return self._build_study_response(research_study, tenant_id, include_details=True)
        except Exception as e:
            logger.error(f"❌ Error fetching research study {study_id}: {str(e)}")
            raise

    def updateStudy(self, study_id: int, data: UpdateResearchStudyDto, tenant_id: UUID) -> ResearchStudyResponse:
        try:
            existing_study = self.repository.get_research_study_by_id(study_id, tenant_id)
            if not existing_study:
                raise TaxonomyNotFoundException(f"Research study with ID {study_id} not found")
            
            # Check if updating to a name that already exists (for another study)
            if data.studyName:
                existing_name_study = self.repository.get_research_study_by_name(data.studyName, tenant_id)
                if existing_name_study and existing_name_study.id != study_id:
                    raise TaxonomyValidationException(f"Research study with name '{data.studyName}' already exists")
            
            update_data = data.model_dump(exclude_unset=True)
            
            # Handle date conversion
            if update_data.get('startDate') and isinstance(update_data['startDate'], str):
                update_data['startDate'] = datetime.fromisoformat(update_data['startDate'].replace('Z', '+00:00'))
            
            if update_data.get('endDate') and isinstance(update_data['endDate'], str):
                update_data['endDate'] = datetime.fromisoformat(update_data['endDate'].replace('Z', '+00:00'))
            
            research_study = self.repository.update_research_study(study_id, update_data, tenant_id)
            
            logger.info(f"✅ Updated research study: {research_study.studyName} (ID: {research_study.id})")
            return self._build_study_response(research_study, tenant_id)
        except Exception as e:
            logger.error(f"❌ Error updating research study {study_id}: {str(e)}")
            raise

    def deleteStudy(self, study_id: int, tenant_id: UUID) -> Dict[str, Any]:
        try:
            existing_study = self.repository.get_research_study_by_id(study_id, tenant_id)
            if not existing_study:
                raise TaxonomyNotFoundException(f"Research study with ID {study_id} not found")
            
            success = self.repository.delete_research_study(study_id, tenant_id)
            if not success:
                raise TaxonomyNotFoundException(f"Research study with ID {study_id} not found")
            
            logger.info(f"✅ Deleted research study ID: {study_id}")
            return {"message": "Research study deleted successfully"}
        except Exception as e:
            logger.error(f"❌ Error deleting research study {study_id}: {str(e)}")
            raise

    # ==================== STUDY PARTICIPANT METHODS ====================

    def addParticipant(self, data: CreateStudyParticipantDto, tenant_id: UUID) -> StudyParticipantResponse:
        try:
            logger.debug(f"👥 Adding study participant with data: {data.model_dump()}")
            
            # Validate research study exists
            if not self.repository.research_study_exists(data.researchStudyId, tenant_id):
                raise TaxonomyNotFoundException(f"Research study with ID {data.researchStudyId} not found")
            
            # Validate plant species exists if provided
            if data.plantSpeciesId and not self.repository.plant_species_exists(data.plantSpeciesId, tenant_id):
                raise TaxonomyNotFoundException(f"Plant species with ID {data.plantSpeciesId} not found")
            
            # Validate individual plant exists if provided
            if data.individualPlantId and not self.repository.individual_plant_exists(data.individualPlantId, tenant_id):
                raise TaxonomyNotFoundException(f"Individual plant with ID {data.individualPlantId} not found")
            
            participant_data = data.model_dump()
            
            # Handle date conversion
            if participant_data.get('enrollmentDate') and isinstance(participant_data['enrollmentDate'], str):
                participant_data['enrollmentDate'] = datetime.fromisoformat(participant_data['enrollmentDate'].replace('Z', '+00:00'))
            
            study_participant = self.repository.create_study_participant(participant_data, tenant_id)
            
            logger.info(f"✅ Added study participant: Study {study_participant.researchStudyId} (ID: {study_participant.id})")
            return self._build_participant_response(study_participant)
            
        except Exception as e:
            logger.error(f"❌ Error adding study participant: {str(e)}")
            raise

    def findParticipantById(self, participant_id: int, tenant_id: UUID) -> StudyParticipantResponse:
        try:
            study_participant = self.repository.get_study_participant_by_id(participant_id, tenant_id)
            if not study_participant:
                raise TaxonomyNotFoundException(f"Study participant with ID {participant_id} not found")
            return self._build_participant_response(study_participant)
        except Exception as e:
            logger.error(f"❌ Error fetching study participant {participant_id}: {str(e)}")
            raise

    def updateParticipant(self, participant_id: int, data: UpdateStudyParticipantDto, tenant_id: UUID) -> StudyParticipantResponse:
        try:
            existing_participant = self.repository.get_study_participant_by_id(participant_id, tenant_id)
            if not existing_participant:
                raise TaxonomyNotFoundException(f"Study participant with ID {participant_id} not found")
            
            update_data = data.model_dump(exclude_unset=True)
            
            # Handle date conversion
            if update_data.get('enrollmentDate') and isinstance(update_data['enrollmentDate'], str):
                update_data['enrollmentDate'] = datetime.fromisoformat(update_data['enrollmentDate'].replace('Z', '+00:00'))
            
            study_participant = self.repository.update_study_participant(participant_id, update_data, tenant_id)
            
            logger.info(f"✅ Updated study participant ID: {study_participant.id}")
            return self._build_participant_response(study_participant)
        except Exception as e:
            logger.error(f"❌ Error updating study participant {participant_id}: {str(e)}")
            raise

    def removeParticipant(self, participant_id: int, tenant_id: UUID) -> Dict[str, Any]:
        try:
            existing_participant = self.repository.get_study_participant_by_id(participant_id, tenant_id)
            if not existing_participant:
                raise TaxonomyNotFoundException(f"Study participant with ID {participant_id} not found")
            
            success = self.repository.delete_study_participant(participant_id, tenant_id)
            if not success:
                raise TaxonomyNotFoundException(f"Study participant with ID {participant_id} not found")
            
            logger.info(f"✅ Removed study participant ID: {participant_id}")
            return {"message": "Study participant removed successfully"}
        except Exception as e:
            logger.error(f"❌ Error removing study participant {participant_id}: {str(e)}")
            raise

    # ==================== RESEARCH FINDING METHODS ====================

    def addFinding(self, data: CreateResearchFindingDto, tenant_id: UUID) -> ResearchFindingResponse:
        try:
            logger.debug(f"📊 Adding research finding with data: {data.model_dump()}")
            
            # Validate research study exists
            if not self.repository.research_study_exists(data.researchStudyId, tenant_id):
                raise TaxonomyNotFoundException(f"Research study with ID {data.researchStudyId} not found")
            
            # Validate plant species exists if provided
            if data.plantSpeciesId and not self.repository.plant_species_exists(data.plantSpeciesId, tenant_id):
                raise TaxonomyNotFoundException(f"Plant species with ID {data.plantSpeciesId} not found")
            
            # Validate disease exists if provided
            if data.diseaseId and not self.repository.disease_exists(data.diseaseId, tenant_id):
                raise TaxonomyNotFoundException(f"Disease with ID {data.diseaseId} not found")
            
            finding_data = data.model_dump()
            
            # Handle date conversion
            if finding_data.get('findingDate') and isinstance(finding_data['findingDate'], str):
                finding_data['findingDate'] = datetime.fromisoformat(finding_data['findingDate'].replace('Z', '+00:00'))
            
            research_finding = self.repository.create_research_finding(finding_data, tenant_id)
            
            logger.info(f"✅ Added research finding: Study {research_finding.researchStudyId} (ID: {research_finding.id})")
            return self._build_finding_response(research_finding)
            
        except Exception as e:
            logger.error(f"❌ Error adding research finding: {str(e)}")
            raise

    def findAllFindings(self, params: Optional[Dict[str, Any]], tenant_id: UUID) -> List[ResearchFindingResponse]:
        try:
            study_id = params.get('studyId') if params else None
            
            logger.debug(f"🔍 Fetching research findings - studyId: {study_id}")
            
            data = self.repository.get_all_research_findings(tenant_id, study_id)
            
            finding_responses = [self._build_finding_response(finding) for finding in data]
            
            logger.info(f"✅ Found {len(finding_responses)} research findings")
            
            return finding_responses
        except Exception as e:
            logger.error(f"❌ Error fetching research findings: {str(e)}")
            raise

    def findFindingById(self, finding_id: int, tenant_id: UUID) -> ResearchFindingResponse:
        try:
            research_finding = self.repository.get_research_finding_by_id(finding_id, tenant_id)
            if not research_finding:
                raise TaxonomyNotFoundException(f"Research finding with ID {finding_id} not found")
            return self._build_finding_response(research_finding)
        except Exception as e:
            logger.error(f"❌ Error fetching research finding {finding_id}: {str(e)}")
            raise

    def updateFinding(self, finding_id: int, data: UpdateResearchFindingDto, tenant_id: UUID) -> ResearchFindingResponse:
        try:
            existing_finding = self.repository.get_research_finding_by_id(finding_id, tenant_id)
            if not existing_finding:
                raise TaxonomyNotFoundException(f"Research finding with ID {finding_id} not found")
            
            # Validate plant species exists if being updated
            if data.plantSpeciesId and not self.repository.plant_species_exists(data.plantSpeciesId, tenant_id):
                raise TaxonomyNotFoundException(f"Plant species with ID {data.plantSpeciesId} not found")
            
            # Validate disease exists if being updated
            if data.diseaseId and not self.repository.disease_exists(data.diseaseId, tenant_id):
                raise TaxonomyNotFoundException(f"Disease with ID {data.diseaseId} not found")
            
            update_data = data.model_dump(exclude_unset=True)
            
            # Handle date conversion
            if update_data.get('findingDate') and isinstance(update_data['findingDate'], str):
                update_data['findingDate'] = datetime.fromisoformat(update_data['findingDate'].replace('Z', '+00:00'))
            
            research_finding = self.repository.update_research_finding(finding_id, update_data, tenant_id)
            
            logger.info(f"✅ Updated research finding ID: {research_finding.id}")
            return self._build_finding_response(research_finding)
        except Exception as e:
            logger.error(f"❌ Error updating research finding {finding_id}: {str(e)}")
            raise

    def deleteFinding(self, finding_id: int, tenant_id: UUID) -> Dict[str, Any]:
        try:
            existing_finding = self.repository.get_research_finding_by_id(finding_id, tenant_id)
            if not existing_finding:
                raise TaxonomyNotFoundException(f"Research finding with ID {finding_id} not found")
            
            success = self.repository.delete_research_finding(finding_id, tenant_id)
            if not success:
                raise TaxonomyNotFoundException(f"Research finding with ID {finding_id} not found")
            
            logger.info(f"✅ Deleted research finding ID: {finding_id}")
            return {"message": "Research finding deleted successfully"}
        except Exception as e:
            logger.error(f"❌ Error deleting research finding {finding_id}: {str(e)}")
            raise

    # ==================== HELPER METHODS ====================

    def _build_study_response(self, research_study, tenant_id: UUID, include_details: bool = False) -> ResearchStudyResponse:
        """Build ResearchStudyResponse with proper counts"""
        counts = self.repository.get_research_study_counts(research_study, tenant_id)
        
        response_data = {
            "id": research_study.id,
            "studyName": research_study.studyName,
            "studyType": research_study.studyType,
            "objective": research_study.objective,
            "startDate": research_study.startDate,
            "endDate": research_study.endDate,
            "principalInvestigator": research_study.principalInvestigator,
            "status": research_study.status,
            "description": research_study.description,
            "createdAt": research_study.createdAt,
            "updatedAt": research_study.updatedAt,
            "_count": ResearchStudyCount(**counts)
        }
        
        if include_details:
            # Add participants
            if hasattr(research_study, 'participants') and research_study.participants:
                response_data["participants"] = [
                    {
                        "id": participant.id,
                        "participantRole": participant.participantRole,
                        "enrollmentDate": participant.enrollmentDate,
                        "plantSpecies": {
                            "id": participant.plantSpecies.id,
                            "scientificName": participant.plantSpecies.scientificName,
                            "commonName": participant.plantSpecies.commonName
                        } if participant.plantSpecies else None,
                        "individualPlant": {
                            "id": participant.individualPlant.id,
                            "plantTag": participant.individualPlant.plantTag,
                            "plantName": participant.individualPlant.plantName,
                            "species": {
                                "scientificName": participant.individualPlant.species.scientificName
                            } if participant.individualPlant.species else None
                        } if participant.individualPlant else None
                    } for participant in research_study.participants
                ]
            
            # Add findings
            if hasattr(research_study, 'findings') and research_study.findings:
                response_data["findings"] = [
                    {
                        "id": finding.id,
                        "findingType": finding.findingType,
                        "findingDate": finding.findingDate,
                        "summary": finding.summary,
                        "plantSpecies": {
                            "id": finding.plantSpecies.id,
                            "scientificName": finding.plantSpecies.scientificName
                        } if finding.plantSpecies else None,
                        "disease": {
                            "id": finding.disease.id,
                            "diseaseName": finding.disease.diseaseName
                        } if finding.disease else None
                    } for finding in research_study.findings
                ]
        
        return ResearchStudyResponse(**response_data)

    def _build_participant_response(self, study_participant) -> StudyParticipantResponse:
        """Build StudyParticipantResponse with relationships"""
        response_data = {
            "id": study_participant.id,
            "researchStudyId": study_participant.researchStudyId,
            "plantSpeciesId": study_participant.plantSpeciesId,
            "individualPlantId": study_participant.individualPlantId,
            "participantRole": study_participant.participantRole,
            "enrollmentDate": study_participant.enrollmentDate,
            "notes": study_participant.notes,
            "createdAt": study_participant.createdAt,
            "updatedAt": study_participant.updatedAt
        }
        
        # Add research study info if available
        if hasattr(study_participant, 'researchStudy') and study_participant.researchStudy:
            response_data["researchStudy"] = {
                "id": study_participant.researchStudy.id,
                "studyName": study_participant.researchStudy.studyName,
                "status": study_participant.researchStudy.status
            }
        
        # Add plant species info if available
        if hasattr(study_participant, 'plantSpecies') and study_participant.plantSpecies:
            response_data["plantSpecies"] = {
                "id": study_participant.plantSpecies.id,
                "scientificName": study_participant.plantSpecies.scientificName,
                "commonName": study_participant.plantSpecies.commonName
            }
        
        # Add individual plant info if available
        if hasattr(study_participant, 'individualPlant') and study_participant.individualPlant:
            response_data["individualPlant"] = {
                "id": study_participant.individualPlant.id,
                "plantTag": study_participant.individualPlant.plantTag,
                "plantName": study_participant.individualPlant.plantName,
                "species": {
                    "scientificName": study_participant.individualPlant.species.scientificName
                } if study_participant.individualPlant.species else None
            }
        
        return StudyParticipantResponse(**response_data)

    def _build_finding_response(self, research_finding) -> ResearchFindingResponse:
        """Build ResearchFindingResponse with relationships"""
        response_data = {
            "id": research_finding.id,
            "researchStudyId": research_finding.researchStudyId,
            "plantSpeciesId": research_finding.plantSpeciesId,
            "diseaseId": research_finding.diseaseId,
            "findingType": research_finding.findingType,
            "findingDate": research_finding.findingDate,
            "summary": research_finding.summary,
            "details": research_finding.details,
            "createdAt": research_finding.createdAt,
            "updatedAt": research_finding.updatedAt
        }
        
        # Add research study info if available
        if hasattr(research_finding, 'researchStudy') and research_finding.researchStudy:
            response_data["researchStudy"] = {
                "id": research_finding.researchStudy.id,
                "studyName": research_finding.researchStudy.studyName,
                "status": research_finding.researchStudy.status
            }
        
        # Add plant species info if available
        if hasattr(research_finding, 'plantSpecies') and research_finding.plantSpecies:
            response_data["plantSpecies"] = {
                "id": research_finding.plantSpecies.id,
                "scientificName": research_finding.plantSpecies.scientificName,
                "commonName": research_finding.plantSpecies.commonName
            }
        
        # Add disease info if available
        if hasattr(research_finding, 'disease') and research_finding.disease:
            response_data["disease"] = {
                "id": research_finding.disease.id,
                "diseaseName": research_finding.disease.diseaseName,
                "diseaseType": research_finding.disease.diseaseType
            }
        
        return ResearchFindingResponse(**response_data)
