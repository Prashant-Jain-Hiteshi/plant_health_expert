import logging
from typing import List, Optional, Tuple, Dict, Any
from uuid import UUID
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import and_, or_, func, desc
from sqlalchemy.exc import IntegrityError

from app.models.research_study import ResearchStudy
from app.models.study_participant import StudyParticipant
from app.models.research_finding import ResearchFinding
from app.models.plant_species import PlantSpecies
from app.models.individual_plant import IndividualPlant
from app.models.disease import Disease

logger = logging.getLogger(__name__)


class ResearchRepository:
    def __init__(self, db: Session):
        self.db = db

    # ==================== RESEARCH STUDY METHODS ====================

    def create_research_study(self, study_data: Dict[str, Any], tenant_id: UUID) -> ResearchStudy:
        """Create a new research study"""
        study_data["tenant_id"] = str(tenant_id)
        research_study = ResearchStudy(**study_data)
        self.db.add(research_study)
        self.db.commit()
        self.db.refresh(research_study)
        return research_study

    def get_research_study_by_name(self, name: str, tenant_id: UUID) -> Optional[ResearchStudy]:
        """Get research study by name"""
        return self.db.query(ResearchStudy).filter(
            and_(
                ResearchStudy.studyName.ilike(name),
                ResearchStudy.tenant_id == str(tenant_id)
            )
        ).first()

    def get_all_research_studies(
        self, 
        tenant_id: UUID, 
        skip: int = 0, 
        take: int = 50,
        search: Optional[str] = None
    ) -> Tuple[List[ResearchStudy], int]:
        """Get all research studies with filtering and pagination"""
        query = self.db.query(ResearchStudy).filter(
            ResearchStudy.tenant_id == str(tenant_id)
        )
        
        # Apply search filter
        if search:
            query = query.filter(
                ResearchStudy.studyName.ilike(f"%{search}%")
            )
        
        # Get total count
        total = query.count()
        
        # Apply pagination and ordering
        data = query.order_by(desc(ResearchStudy.startDate)).offset(skip).limit(take).all()
        
        return data, total

    def get_research_study_by_id(self, study_id: int, tenant_id: UUID) -> Optional[ResearchStudy]:
        """Get research study by ID with relationships"""
        return self.db.query(ResearchStudy).filter(
            and_(
                ResearchStudy.id == study_id,
                ResearchStudy.tenant_id == str(tenant_id)
            )
        ).options(
            joinedload(ResearchStudy.participants).joinedload(StudyParticipant.plantSpecies),
            joinedload(ResearchStudy.participants).joinedload(StudyParticipant.individualPlant).joinedload(IndividualPlant.species),
            joinedload(ResearchStudy.findings).joinedload(ResearchFinding.plantSpecies),
            joinedload(ResearchStudy.findings).joinedload(ResearchFinding.disease)
        ).first()

    def update_research_study(self, study_id: int, update_data: Dict[str, Any], tenant_id: UUID) -> ResearchStudy:
        """Update research study"""
        research_study = self.get_research_study_by_id(study_id, tenant_id)
        if research_study:
            for key, value in update_data.items():
                setattr(research_study, key, value)
            self.db.commit()
            self.db.refresh(research_study)
        return research_study

    def delete_research_study(self, study_id: int, tenant_id: UUID) -> bool:
        """Delete research study"""
        research_study = self.get_research_study_by_id(study_id, tenant_id)
        if research_study:
            self.db.delete(research_study)
            self.db.commit()
            return True
        return False

    def research_study_exists(self, study_id: int, tenant_id: UUID) -> bool:
        """Check if research study exists"""
        return self.db.query(ResearchStudy).filter(
            and_(
                ResearchStudy.id == study_id,
                ResearchStudy.tenant_id == str(tenant_id)
            )
        ).first() is not None

    # ==================== STUDY PARTICIPANT METHODS ====================

    def create_study_participant(self, participant_data: Dict[str, Any], tenant_id: UUID) -> StudyParticipant:
        """Create a new study participant"""
        participant_data["tenant_id"] = str(tenant_id)
        study_participant = StudyParticipant(**participant_data)
        self.db.add(study_participant)
        self.db.commit()
        self.db.refresh(study_participant)
        return study_participant

    def get_study_participant_by_id(self, participant_id: int, tenant_id: UUID) -> Optional[StudyParticipant]:
        """Get study participant by ID with relationships"""
        return self.db.query(StudyParticipant).filter(
            and_(
                StudyParticipant.id == participant_id,
                StudyParticipant.tenant_id == str(tenant_id)
            )
        ).options(
            joinedload(StudyParticipant.researchStudy),
            joinedload(StudyParticipant.plantSpecies),
            joinedload(StudyParticipant.individualPlant).joinedload(IndividualPlant.species)
        ).first()

    def update_study_participant(self, participant_id: int, update_data: Dict[str, Any], tenant_id: UUID) -> StudyParticipant:
        """Update study participant"""
        study_participant = self.get_study_participant_by_id(participant_id, tenant_id)
        if study_participant:
            for key, value in update_data.items():
                setattr(study_participant, key, value)
            self.db.commit()
            self.db.refresh(study_participant)
        return study_participant

    def delete_study_participant(self, participant_id: int, tenant_id: UUID) -> bool:
        """Delete study participant"""
        study_participant = self.get_study_participant_by_id(participant_id, tenant_id)
        if study_participant:
            self.db.delete(study_participant)
            self.db.commit()
            return True
        return False

    # ==================== RESEARCH FINDING METHODS ====================

    def create_research_finding(self, finding_data: Dict[str, Any], tenant_id: UUID) -> ResearchFinding:
        """Create a new research finding"""
        finding_data["tenant_id"] = str(tenant_id)
        research_finding = ResearchFinding(**finding_data)
        self.db.add(research_finding)
        self.db.commit()
        self.db.refresh(research_finding)
        return research_finding

    def get_all_research_findings(
        self, 
        tenant_id: UUID,
        study_id: Optional[int] = None
    ) -> List[ResearchFinding]:
        """Get all research findings with filtering"""
        query = self.db.query(ResearchFinding).filter(
            ResearchFinding.tenant_id == str(tenant_id)
        )
        
        # Apply study filter
        if study_id:
            query = query.filter(ResearchFinding.researchStudyId == study_id)
        
        # Apply ordering
        data = query.options(
            joinedload(ResearchFinding.researchStudy),
            joinedload(ResearchFinding.plantSpecies),
            joinedload(ResearchFinding.disease)
        ).order_by(desc(ResearchFinding.findingDate)).all()
        
        return data

    def get_research_finding_by_id(self, finding_id: int, tenant_id: UUID) -> Optional[ResearchFinding]:
        """Get research finding by ID with relationships"""
        return self.db.query(ResearchFinding).filter(
            and_(
                ResearchFinding.id == finding_id,
                ResearchFinding.tenant_id == str(tenant_id)
            )
        ).options(
            joinedload(ResearchFinding.researchStudy),
            joinedload(ResearchFinding.plantSpecies),
            joinedload(ResearchFinding.disease)
        ).first()

    def update_research_finding(self, finding_id: int, update_data: Dict[str, Any], tenant_id: UUID) -> ResearchFinding:
        """Update research finding"""
        research_finding = self.get_research_finding_by_id(finding_id, tenant_id)
        if research_finding:
            for key, value in update_data.items():
                setattr(research_finding, key, value)
            self.db.commit()
            self.db.refresh(research_finding)
        return research_finding

    def delete_research_finding(self, finding_id: int, tenant_id: UUID) -> bool:
        """Delete research finding"""
        research_finding = self.get_research_finding_by_id(finding_id, tenant_id)
        if research_finding:
            self.db.delete(research_finding)
            self.db.commit()
            return True
        return False

    # ==================== VALIDATION METHODS ====================

    def plant_species_exists(self, species_id: int, tenant_id: UUID) -> bool:
        """Check if plant species exists"""
        return self.db.query(PlantSpecies).filter(
            and_(
                PlantSpecies.id == species_id,
                PlantSpecies.tenant_id == str(tenant_id)
            )
        ).first() is not None

    def individual_plant_exists(self, plant_id: int, tenant_id: UUID) -> bool:
        """Check if individual plant exists"""
        return self.db.query(IndividualPlant).filter(
            and_(
                IndividualPlant.id == plant_id,
                IndividualPlant.tenant_id == str(tenant_id)
            )
        ).first() is not None

    def disease_exists(self, disease_id: int, tenant_id: UUID) -> bool:
        """Check if disease exists"""
        return self.db.query(Disease).filter(
            and_(
                Disease.id == disease_id,
                Disease.tenant_id == str(tenant_id)
            )
        ).first() is not None

    # ==================== COUNT METHODS ====================

    def get_research_study_counts(self, research_study: ResearchStudy, tenant_id: UUID) -> Dict[str, int]:
        """Get counts for related entities"""
        participants_count = self.db.query(func.count(StudyParticipant.id)).filter(
            and_(
                StudyParticipant.researchStudyId == research_study.id,
                StudyParticipant.tenant_id == str(tenant_id)
            )
        ).scalar() or 0
        
        findings_count = self.db.query(func.count(ResearchFinding.id)).filter(
            and_(
                ResearchFinding.researchStudyId == research_study.id,
                ResearchFinding.tenant_id == str(tenant_id)
            )
        ).scalar() or 0
        
        return {
            "participants": participants_count,
            "findings": findings_count
        }

    # ==================== STATISTICS METHODS ====================

    def get_study_statistics(self, study_id: int, tenant_id: UUID) -> Dict[str, Any]:
        """Get comprehensive statistics for a study"""
        study = self.get_research_study_by_id(study_id, tenant_id)
        if not study:
            return None
        
        # Get participant role distribution
        participant_roles = self.db.query(
            StudyParticipant.participantRole,
            func.count(StudyParticipant.id)
        ).filter(
            and_(
                StudyParticipant.researchStudyId == study_id,
                StudyParticipant.tenant_id == str(tenant_id)
            )
        ).group_by(StudyParticipant.participantRole).all()
        
        # Get finding type distribution
        finding_types = self.db.query(
            ResearchFinding.findingType,
            func.count(ResearchFinding.id)
        ).filter(
            and_(
                ResearchFinding.researchStudyId == study_id,
                ResearchFinding.tenant_id == str(tenant_id)
            )
        ).group_by(ResearchFinding.findingType).all()
        
        # Calculate study duration
        study_duration = None
        if study.endDate and study.startDate:
            study_duration = (study.endDate - study.startDate).days
        
        return {
            "studyId": study.id,
            "studyName": study.studyName,
            "totalParticipants": sum(count for _, count in participant_roles),
            "totalFindings": sum(count for _, count in finding_types),
            "participantsByRole": {role or "Unspecified": count for role, count in participant_roles},
            "findingsByType": {finding_type or "Unspecified": count for finding_type, count in finding_types},
            "studyDuration": study_duration
        }

    def get_research_summary(self, tenant_id: UUID) -> Dict[str, Any]:
        """Get overall research summary for a tenant"""
        total_studies = self.db.query(func.count(ResearchStudy.id)).filter(
            ResearchStudy.tenant_id == str(tenant_id)
        ).scalar() or 0
        
        active_studies = self.db.query(func.count(ResearchStudy.id)).filter(
            and_(
                ResearchStudy.tenant_id == str(tenant_id),
                ResearchStudy.status == 'Active'
            )
        ).scalar() or 0
        
        completed_studies = self.db.query(func.count(ResearchStudy.id)).filter(
            and_(
                ResearchStudy.tenant_id == str(tenant_id),
                ResearchStudy.status == 'Completed'
            )
        ).scalar() or 0
        
        total_participants = self.db.query(func.count(StudyParticipant.id)).filter(
            StudyParticipant.tenant_id == str(tenant_id)
        ).scalar() or 0
        
        total_findings = self.db.query(func.count(ResearchFinding.id)).filter(
            ResearchFinding.tenant_id == str(tenant_id)
        ).scalar() or 0
        
        # Get recent studies
        recent_studies = self.db.query(ResearchStudy).filter(
            ResearchStudy.tenant_id == str(tenant_id)
        ).order_by(desc(ResearchStudy.createdAt)).limit(5).all()
        
        return {
            "totalStudies": total_studies,
            "activeStudies": active_studies,
            "completedStudies": completed_studies,
            "totalParticipants": total_participants,
            "totalFindings": total_findings,
            "recentStudies": recent_studies
        }
