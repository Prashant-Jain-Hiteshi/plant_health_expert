import logging
from typing import List, Optional, Tuple, Dict, Any
from uuid import UUID
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import and_, or_, func, desc
from sqlalchemy.exc import IntegrityError

from app.models.disease import Disease
from app.models.disease_symptom import DiseaseSymptom
from app.models.disease_symptom_relationship import DiseaseSymptomRelationship
from app.models.plant_disease_susceptibility import PlantDiseaseSusceptibility
from app.models.plant_species import PlantSpecies

logger = logging.getLogger(__name__)


class DiseaseRepository:
    def __init__(self, db: Session):
        self.db = db

    # ==================== DISEASE METHODS ====================

    def create_disease(self, disease_data: Dict[str, Any], tenant_id: UUID) -> Disease:
        """Create a new disease"""
        disease_data["tenant_id"] = str(tenant_id)
        disease = Disease(**disease_data)
        self.db.add(disease)
        self.db.commit()
        self.db.refresh(disease)
        return disease

    def get_disease_by_name(self, name: str, tenant_id: UUID) -> Optional[Disease]:
        """Get disease by name"""
        return self.db.query(Disease).filter(
            and_(
                Disease.diseaseName.ilike(name),
                Disease.tenant_id == str(tenant_id)
            )
        ).first()

    def get_all_diseases(
        self, 
        tenant_id: UUID, 
        skip: int = 0, 
        take: int = 50,
        search: Optional[str] = None
    ) -> Tuple[List[Disease], int]:
        """Get all diseases with search and pagination"""
        query = self.db.query(Disease).filter(Disease.tenant_id == str(tenant_id))
        
        # Apply search filter
        if search:
            search_filter = or_(
                Disease.diseaseName.ilike(f"%{search}%"),
                Disease.diseaseType.ilike(f"%{search}%"),
                Disease.pathogenType.ilike(f"%{search}%"),
                Disease.description.ilike(f"%{search}%"),
                Disease.severity.ilike(f"%{search}%")
            )
            query = query.filter(search_filter)
        
        # Get total count
        total = query.count()
        
        # Apply pagination and ordering
        data = query.order_by(Disease.diseaseName).offset(skip).limit(take).all()
        
        return data, total

    def get_disease_by_id(self, disease_id: int, tenant_id: UUID) -> Optional[Disease]:
        """Get disease by ID with full relationships"""
        return self.db.query(Disease).filter(
            and_(
                Disease.id == disease_id,
                Disease.tenant_id == str(tenant_id)
            )
        ).options(
            joinedload(Disease.symptoms).joinedload(DiseaseSymptomRelationship.symptom),
            joinedload(Disease.susceptibilities).joinedload(PlantDiseaseSusceptibility.species)
        ).first()

    def update_disease(self, disease_id: int, update_data: Dict[str, Any], tenant_id: UUID) -> Disease:
        """Update disease"""
        disease = self.get_disease_by_id(disease_id, tenant_id)
        if disease:
            for key, value in update_data.items():
                setattr(disease, key, value)
            self.db.commit()
            self.db.refresh(disease)
        return disease

    def delete_disease(self, disease_id: int, tenant_id: UUID) -> bool:
        """Delete disease"""
        disease = self.get_disease_by_id(disease_id, tenant_id)
        if disease:
            self.db.delete(disease)
            self.db.commit()
            return True
        return False

    def disease_exists(self, disease_id: int, tenant_id: UUID) -> bool:
        """Check if disease exists"""
        return self.db.query(Disease).filter(
            and_(
                Disease.id == disease_id,
                Disease.tenant_id == str(tenant_id)
            )
        ).first() is not None

    # ==================== DISEASE SYMPTOM METHODS ====================

    def create_disease_symptom(self, symptom_data: Dict[str, Any], tenant_id: UUID) -> DiseaseSymptom:
        """Create a new disease symptom"""
        symptom_data["tenant_id"] = str(tenant_id)
        symptom = DiseaseSymptom(**symptom_data)
        self.db.add(symptom)
        self.db.commit()
        self.db.refresh(symptom)
        return symptom

    def get_symptom_by_name(self, name: str, tenant_id: UUID) -> Optional[DiseaseSymptom]:
        """Get symptom by name"""
        return self.db.query(DiseaseSymptom).filter(
            and_(
                DiseaseSymptom.symptomName.ilike(name),
                DiseaseSymptom.tenant_id == str(tenant_id)
            )
        ).first()

    def get_all_symptoms(self, tenant_id: UUID) -> List[DiseaseSymptom]:
        """Get all symptoms for a tenant"""
        return self.db.query(DiseaseSymptom).filter(
            DiseaseSymptom.tenant_id == str(tenant_id)
        ).order_by(DiseaseSymptom.symptomName).all()

    def get_symptom_by_id(self, symptom_id: int, tenant_id: UUID) -> Optional[DiseaseSymptom]:
        """Get symptom by ID with relationships"""
        return self.db.query(DiseaseSymptom).filter(
            and_(
                DiseaseSymptom.id == symptom_id,
                DiseaseSymptom.tenant_id == str(tenant_id)
            )
        ).options(
            joinedload(DiseaseSymptom.diseaseRelationships).joinedload(DiseaseSymptomRelationship.disease)
        ).first()

    def update_symptom(self, symptom_id: int, update_data: Dict[str, Any], tenant_id: UUID) -> DiseaseSymptom:
        """Update symptom"""
        symptom = self.get_symptom_by_id(symptom_id, tenant_id)
        if symptom:
            for key, value in update_data.items():
                setattr(symptom, key, value)
            self.db.commit()
            self.db.refresh(symptom)
        return symptom

    def delete_symptom(self, symptom_id: int, tenant_id: UUID) -> bool:
        """Delete symptom"""
        symptom = self.get_symptom_by_id(symptom_id, tenant_id)
        if symptom:
            self.db.delete(symptom)
            self.db.commit()
            return True
        return False

    def symptom_exists(self, symptom_id: int, tenant_id: UUID) -> bool:
        """Check if symptom exists"""
        return self.db.query(DiseaseSymptom).filter(
            and_(
                DiseaseSymptom.id == symptom_id,
                DiseaseSymptom.tenant_id == str(tenant_id)
            )
        ).first() is not None

    # ==================== DISEASE SYMPTOM RELATIONSHIP METHODS ====================

    def create_disease_symptom_relationship(self, relationship_data: Dict[str, Any], tenant_id: UUID) -> DiseaseSymptomRelationship:
        """Create a new disease-symptom relationship"""
        relationship_data["tenant_id"] = str(tenant_id)
        relationship = DiseaseSymptomRelationship(**relationship_data)
        self.db.add(relationship)
        self.db.commit()
        self.db.refresh(relationship)
        return relationship

    def get_relationship_by_id(self, relationship_id: int, tenant_id: UUID) -> Optional[DiseaseSymptomRelationship]:
        """Get relationship by ID"""
        return self.db.query(DiseaseSymptomRelationship).filter(
            and_(
                DiseaseSymptomRelationship.id == relationship_id,
                DiseaseSymptomRelationship.tenant_id == str(tenant_id)
            )
        ).options(
            joinedload(DiseaseSymptomRelationship.disease),
            joinedload(DiseaseSymptomRelationship.symptom)
        ).first()

    def get_existing_relationship(self, disease_id: int, symptom_id: int, tenant_id: UUID) -> Optional[DiseaseSymptomRelationship]:
        """Check if relationship already exists"""
        return self.db.query(DiseaseSymptomRelationship).filter(
            and_(
                DiseaseSymptomRelationship.diseaseId == disease_id,
                DiseaseSymptomRelationship.symptomId == symptom_id,
                DiseaseSymptomRelationship.tenant_id == str(tenant_id)
            )
        ).first()

    def update_relationship(self, relationship_id: int, update_data: Dict[str, Any], tenant_id: UUID) -> DiseaseSymptomRelationship:
        """Update relationship"""
        relationship = self.get_relationship_by_id(relationship_id, tenant_id)
        if relationship:
            for key, value in update_data.items():
                setattr(relationship, key, value)
            self.db.commit()
            self.db.refresh(relationship)
        return relationship

    def delete_relationship(self, relationship_id: int, tenant_id: UUID) -> bool:
        """Delete relationship"""
        relationship = self.get_relationship_by_id(relationship_id, tenant_id)
        if relationship:
            self.db.delete(relationship)
            self.db.commit()
            return True
        return False

    # ==================== PLANT DISEASE SUSCEPTIBILITY METHODS ====================

    def create_susceptibility(self, susceptibility_data: Dict[str, Any], tenant_id: UUID) -> PlantDiseaseSusceptibility:
        """Create a new plant disease susceptibility"""
        susceptibility_data["tenant_id"] = str(tenant_id)
        susceptibility = PlantDiseaseSusceptibility(**susceptibility_data)
        self.db.add(susceptibility)
        self.db.commit()
        self.db.refresh(susceptibility)
        return susceptibility

    def get_susceptibilities_by_species(self, species_id: int, tenant_id: UUID) -> List[PlantDiseaseSusceptibility]:
        """Get all susceptibilities for a plant species"""
        return self.db.query(PlantDiseaseSusceptibility).filter(
            and_(
                PlantDiseaseSusceptibility.plantSpeciesId == species_id,
                PlantDiseaseSusceptibility.tenant_id == str(tenant_id)
            )
        ).options(
            joinedload(PlantDiseaseSusceptibility.disease)
        ).all()

    def get_susceptibility_by_id(self, susceptibility_id: int, tenant_id: UUID) -> Optional[PlantDiseaseSusceptibility]:
        """Get susceptibility by ID"""
        return self.db.query(PlantDiseaseSusceptibility).filter(
            and_(
                PlantDiseaseSusceptibility.id == susceptibility_id,
                PlantDiseaseSusceptibility.tenant_id == str(tenant_id)
            )
        ).options(
            joinedload(PlantDiseaseSusceptibility.species),
            joinedload(PlantDiseaseSusceptibility.disease)
        ).first()

    def get_existing_susceptibility(self, species_id: int, disease_id: int, tenant_id: UUID) -> Optional[PlantDiseaseSusceptibility]:
        """Check if susceptibility already exists"""
        return self.db.query(PlantDiseaseSusceptibility).filter(
            and_(
                PlantDiseaseSusceptibility.plantSpeciesId == species_id,
                PlantDiseaseSusceptibility.diseaseId == disease_id,
                PlantDiseaseSusceptibility.tenant_id == str(tenant_id)
            )
        ).first()

    def update_susceptibility(self, susceptibility_id: int, update_data: Dict[str, Any], tenant_id: UUID) -> PlantDiseaseSusceptibility:
        """Update susceptibility"""
        susceptibility = self.get_susceptibility_by_id(susceptibility_id, tenant_id)
        if susceptibility:
            for key, value in update_data.items():
                setattr(susceptibility, key, value)
            self.db.commit()
            self.db.refresh(susceptibility)
        return susceptibility

    def delete_susceptibility(self, susceptibility_id: int, tenant_id: UUID) -> bool:
        """Delete susceptibility"""
        susceptibility = self.get_susceptibility_by_id(susceptibility_id, tenant_id)
        if susceptibility:
            self.db.delete(susceptibility)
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

    # ==================== COUNT METHODS ====================

    def get_disease_counts(self, disease: Disease, tenant_id: UUID) -> Dict[str, int]:
        """Get counts for related entities"""
        symptoms_count = self.db.query(func.count(DiseaseSymptomRelationship.id)).filter(
            and_(
                DiseaseSymptomRelationship.diseaseId == disease.id,
                DiseaseSymptomRelationship.tenant_id == str(tenant_id)
            )
        ).scalar() or 0
        
        susceptibilities_count = self.db.query(func.count(PlantDiseaseSusceptibility.id)).filter(
            and_(
                PlantDiseaseSusceptibility.diseaseId == disease.id,
                PlantDiseaseSusceptibility.tenant_id == str(tenant_id)
            )
        ).scalar() or 0
        
        return {
            "symptoms": symptoms_count,
            "susceptibilities": susceptibilities_count
        }

    def get_symptom_counts(self, symptom: DiseaseSymptom, tenant_id: UUID) -> Dict[str, int]:
        """Get counts for related entities"""
        relationships_count = self.db.query(func.count(DiseaseSymptomRelationship.id)).filter(
            and_(
                DiseaseSymptomRelationship.symptomId == symptom.id,
                DiseaseSymptomRelationship.tenant_id == str(tenant_id)
            )
        ).scalar() or 0
        
        return {
            "diseaseRelationships": relationships_count
        }

    # ==================== DELETE PROTECTION METHODS ====================

    def check_disease_has_diagnoses(self, disease_id: int, tenant_id: UUID) -> int:
        """Check if disease has any plant diagnoses (placeholder for future implementation)"""
        # TODO: Implement when PlantDiagnosis model is available
        # return self.db.query(func.count(PlantDiagnosis.id)).filter(
        #     and_(
        #         PlantDiagnosis.diseaseId == disease_id,
        #         PlantDiagnosis.tenant_id == str(tenant_id)
        #     )
        # ).scalar() or 0
        return 0

    def check_symptom_has_observations(self, symptom_id: int, tenant_id: UUID) -> int:
        """Check if symptom has any observed symptoms (placeholder for future implementation)"""
        # TODO: Implement when ObservedSymptom model is available
        # return self.db.query(func.count(ObservedSymptom.id)).filter(
        #     and_(
        #         ObservedSymptom.symptomId == symptom_id,
        #         ObservedSymptom.tenant_id == str(tenant_id)
        #     )
        # ).scalar() or 0
        return 0
