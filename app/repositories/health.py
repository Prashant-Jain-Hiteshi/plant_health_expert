import logging
from typing import List, Optional, Tuple, Dict, Any
from uuid import UUID
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import and_, or_, func, desc
from sqlalchemy.exc import IntegrityError

from app.models.health_assessment import HealthAssessment
from app.models.observed_symptom import ObservedSymptom
from app.models.plant_diagnosis import PlantDiagnosis
from app.models.individual_plant import IndividualPlant, HealthStatus
from app.models.disease import Disease
from app.models.disease_symptom import DiseaseSymptom

logger = logging.getLogger(__name__)


class HealthRepository:
    def __init__(self, db: Session):
        self.db = db

    # ==================== HEALTH ASSESSMENT METHODS ====================

    def create_health_assessment(self, assessment_data: Dict[str, Any], tenant_id: UUID) -> HealthAssessment:
        """Create a new health assessment"""
        assessment_data["tenant_id"] = str(tenant_id)
        assessment = HealthAssessment(**assessment_data)
        self.db.add(assessment)
        self.db.commit()
        self.db.refresh(assessment)
        return assessment

    def get_all_health_assessments(
        self, 
        tenant_id: UUID, 
        skip: int = 0, 
        take: int = 50,
        plant_id: Optional[int] = None
    ) -> Tuple[List[HealthAssessment], int]:
        """Get all health assessments with filtering and pagination"""
        query = self.db.query(HealthAssessment).filter(
            HealthAssessment.tenant_id == str(tenant_id)
        )
        
        # Apply plant filter
        if plant_id:
            query = query.filter(HealthAssessment.individualPlantId == plant_id)
        
        # Get total count
        total = query.count()
        
        # Apply pagination and ordering
        data = query.options(
            joinedload(HealthAssessment.plant).joinedload(IndividualPlant.species),
            joinedload(HealthAssessment.observedSymptoms).joinedload(ObservedSymptom.symptom)
        ).order_by(desc(HealthAssessment.assessmentDate)).offset(skip).limit(take).all()
        
        return data, total

    def get_health_assessment_by_id(self, assessment_id: int, tenant_id: UUID) -> Optional[HealthAssessment]:
        """Get health assessment by ID with full relationships"""
        return self.db.query(HealthAssessment).filter(
            and_(
                HealthAssessment.id == assessment_id,
                HealthAssessment.tenant_id == str(tenant_id)
            )
        ).options(
            joinedload(HealthAssessment.plant).joinedload(IndividualPlant.species),
            joinedload(HealthAssessment.plant).joinedload(IndividualPlant.location),
            joinedload(HealthAssessment.observedSymptoms).joinedload(ObservedSymptom.symptom),
            joinedload(HealthAssessment.plantDiagnoses).joinedload(PlantDiagnosis.disease)
        ).first()

    def update_health_assessment(self, assessment_id: int, update_data: Dict[str, Any], tenant_id: UUID) -> HealthAssessment:
        """Update health assessment"""
        assessment = self.get_health_assessment_by_id(assessment_id, tenant_id)
        if assessment:
            for key, value in update_data.items():
                setattr(assessment, key, value)
            self.db.commit()
            self.db.refresh(assessment)
        return assessment

    def delete_health_assessment(self, assessment_id: int, tenant_id: UUID) -> bool:
        """Delete health assessment"""
        assessment = self.get_health_assessment_by_id(assessment_id, tenant_id)
        if assessment:
            self.db.delete(assessment)
            self.db.commit()
            return True
        return False

    # ==================== OBSERVED SYMPTOM METHODS ====================

    def create_observed_symptom(self, symptom_data: Dict[str, Any], tenant_id: UUID) -> ObservedSymptom:
        """Create a new observed symptom"""
        symptom_data["tenant_id"] = str(tenant_id)
        symptom = ObservedSymptom(**symptom_data)
        self.db.add(symptom)
        self.db.commit()
        self.db.refresh(symptom)
        return symptom

    def get_observed_symptom_by_id(self, symptom_id: int, tenant_id: UUID) -> Optional[ObservedSymptom]:
        """Get observed symptom by ID"""
        return self.db.query(ObservedSymptom).filter(
            and_(
                ObservedSymptom.id == symptom_id,
                ObservedSymptom.tenant_id == str(tenant_id)
            )
        ).options(
            joinedload(ObservedSymptom.symptom),
            joinedload(ObservedSymptom.healthAssessment)
        ).first()

    def update_observed_symptom(self, symptom_id: int, update_data: Dict[str, Any], tenant_id: UUID) -> ObservedSymptom:
        """Update observed symptom"""
        symptom = self.get_observed_symptom_by_id(symptom_id, tenant_id)
        if symptom:
            for key, value in update_data.items():
                setattr(symptom, key, value)
            self.db.commit()
            self.db.refresh(symptom)
        return symptom

    def delete_observed_symptom(self, symptom_id: int, tenant_id: UUID) -> bool:
        """Delete observed symptom"""
        symptom = self.get_observed_symptom_by_id(symptom_id, tenant_id)
        if symptom:
            self.db.delete(symptom)
            self.db.commit()
            return True
        return False

    # ==================== PLANT DIAGNOSIS METHODS ====================

    def create_plant_diagnosis(self, diagnosis_data: Dict[str, Any], tenant_id: UUID) -> PlantDiagnosis:
        """Create a new plant diagnosis"""
        diagnosis_data["tenant_id"] = str(tenant_id)
        diagnosis = PlantDiagnosis(**diagnosis_data)
        self.db.add(diagnosis)
        self.db.commit()
        self.db.refresh(diagnosis)
        return diagnosis

    def get_all_plant_diagnoses(
        self, 
        tenant_id: UUID, 
        skip: int = 0, 
        take: int = 50,
        plant_id: Optional[int] = None
    ) -> Tuple[List[PlantDiagnosis], int]:
        """Get all plant diagnoses with filtering and pagination"""
        query = self.db.query(PlantDiagnosis).filter(
            PlantDiagnosis.tenant_id == str(tenant_id)
        )
        
        # Apply plant filter
        if plant_id:
            query = query.filter(PlantDiagnosis.individualPlantId == plant_id)
        
        # Get total count
        total = query.count()
        
        # Apply pagination and ordering
        data = query.options(
            joinedload(PlantDiagnosis.plant).joinedload(IndividualPlant.species),
            joinedload(PlantDiagnosis.disease),
            joinedload(PlantDiagnosis.healthAssessment)
        ).order_by(desc(PlantDiagnosis.diagnosisDate)).offset(skip).limit(take).all()
        
        return data, total

    def get_plant_diagnosis_by_id(self, diagnosis_id: int, tenant_id: UUID) -> Optional[PlantDiagnosis]:
        """Get plant diagnosis by ID with full relationships"""
        return self.db.query(PlantDiagnosis).filter(
            and_(
                PlantDiagnosis.id == diagnosis_id,
                PlantDiagnosis.tenant_id == str(tenant_id)
            )
        ).options(
            joinedload(PlantDiagnosis.plant).joinedload(IndividualPlant.species),
            joinedload(PlantDiagnosis.plant).joinedload(IndividualPlant.location),
            joinedload(PlantDiagnosis.disease),
            joinedload(PlantDiagnosis.healthAssessment)
            # joinedload(PlantDiagnosis.plantTreatments)  # Placeholder for future implementation
        ).first()

    def update_plant_diagnosis(self, diagnosis_id: int, update_data: Dict[str, Any], tenant_id: UUID) -> PlantDiagnosis:
        """Update plant diagnosis"""
        diagnosis = self.get_plant_diagnosis_by_id(diagnosis_id, tenant_id)
        if diagnosis:
            for key, value in update_data.items():
                setattr(diagnosis, key, value)
            self.db.commit()
            self.db.refresh(diagnosis)
        return diagnosis

    def delete_plant_diagnosis(self, diagnosis_id: int, tenant_id: UUID) -> bool:
        """Delete plant diagnosis"""
        diagnosis = self.get_plant_diagnosis_by_id(diagnosis_id, tenant_id)
        if diagnosis:
            self.db.delete(diagnosis)
            self.db.commit()
            return True
        return False

    def update_plant_health_status(self, plant_id: int, health_status: HealthStatus, tenant_id: UUID) -> bool:
        """Update plant health status"""
        plant = self.db.query(IndividualPlant).filter(
            and_(
                IndividualPlant.id == plant_id,
                IndividualPlant.tenant_id == str(tenant_id)
            )
        ).first()
        
        if plant:
            plant.healthStatus = health_status
            self.db.commit()
            return True
        return False

    # ==================== VALIDATION METHODS ====================

    def individual_plant_exists(self, plant_id: int, tenant_id: UUID) -> bool:
        """Check if individual plant exists"""
        return self.db.query(IndividualPlant).filter(
            and_(
                IndividualPlant.id == plant_id,
                IndividualPlant.tenant_id == str(tenant_id)
            )
        ).first() is not None

    def health_assessment_exists(self, assessment_id: int, tenant_id: UUID) -> bool:
        """Check if health assessment exists"""
        return self.db.query(HealthAssessment).filter(
            and_(
                HealthAssessment.id == assessment_id,
                HealthAssessment.tenant_id == str(tenant_id)
            )
        ).first() is not None

    def disease_symptom_exists(self, symptom_id: int, tenant_id: UUID) -> bool:
        """Check if disease symptom exists"""
        return self.db.query(DiseaseSymptom).filter(
            and_(
                DiseaseSymptom.id == symptom_id,
                DiseaseSymptom.tenant_id == str(tenant_id)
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

    # ==================== HELPER METHODS ====================

    def get_plant_health_history(self, plant_id: int, tenant_id: UUID) -> Dict[str, Any]:
        """Get complete health history for a plant"""
        plant = self.db.query(IndividualPlant).filter(
            and_(
                IndividualPlant.id == plant_id,
                IndividualPlant.tenant_id == str(tenant_id)
            )
        ).options(
            joinedload(IndividualPlant.species)
        ).first()
        
        if not plant:
            return None
        
        assessments = self.db.query(HealthAssessment).filter(
            and_(
                HealthAssessment.individualPlantId == plant_id,
                HealthAssessment.tenant_id == str(tenant_id)
            )
        ).options(
            joinedload(HealthAssessment.observedSymptoms).joinedload(ObservedSymptom.symptom)
        ).order_by(desc(HealthAssessment.assessmentDate)).all()
        
        diagnoses = self.db.query(PlantDiagnosis).filter(
            and_(
                PlantDiagnosis.individualPlantId == plant_id,
                PlantDiagnosis.tenant_id == str(tenant_id)
            )
        ).options(
            joinedload(PlantDiagnosis.disease),
            joinedload(PlantDiagnosis.healthAssessment)
        ).order_by(desc(PlantDiagnosis.diagnosisDate)).all()
        
        return {
            "plant": plant,
            "assessments": assessments,
            "diagnoses": diagnoses
        }
