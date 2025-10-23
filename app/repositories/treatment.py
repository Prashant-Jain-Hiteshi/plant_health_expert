import logging
from typing import List, Optional, Tuple, Dict, Any
from uuid import UUID
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import and_, or_, func, desc
from sqlalchemy.exc import IntegrityError

from app.models.treatment_type import TreatmentType
from app.models.treatment import Treatment
from app.models.plant_treatment import PlantTreatment
from app.models.individual_plant import IndividualPlant, HealthStatus
from app.models.plant_diagnosis import PlantDiagnosis

logger = logging.getLogger(__name__)


class TreatmentRepository:
    def __init__(self, db: Session):
        self.db = db

    # ==================== TREATMENT TYPE METHODS ====================

    def create_treatment_type(self, type_data: Dict[str, Any], tenant_id: UUID) -> TreatmentType:
        """Create a new treatment type"""
        type_data["tenant_id"] = str(tenant_id)
        treatment_type = TreatmentType(**type_data)
        self.db.add(treatment_type)
        self.db.commit()
        self.db.refresh(treatment_type)
        return treatment_type

    def get_treatment_type_by_name(self, name: str, tenant_id: UUID) -> Optional[TreatmentType]:
        """Get treatment type by name"""
        return self.db.query(TreatmentType).filter(
            and_(
                TreatmentType.typeName.ilike(name),
                TreatmentType.tenant_id == str(tenant_id)
            )
        ).first()

    def get_all_treatment_types(self, tenant_id: UUID) -> List[TreatmentType]:
        """Get all treatment types for a tenant"""
        return self.db.query(TreatmentType).filter(
            TreatmentType.tenant_id == str(tenant_id)
        ).order_by(TreatmentType.typeName).all()

    def get_treatment_type_by_id(self, type_id: int, tenant_id: UUID) -> Optional[TreatmentType]:
        """Get treatment type by ID with relationships"""
        return self.db.query(TreatmentType).filter(
            and_(
                TreatmentType.id == type_id,
                TreatmentType.tenant_id == str(tenant_id)
            )
        ).options(
            joinedload(TreatmentType.treatments)
        ).first()

    def update_treatment_type(self, type_id: int, update_data: Dict[str, Any], tenant_id: UUID) -> TreatmentType:
        """Update treatment type"""
        treatment_type = self.get_treatment_type_by_id(type_id, tenant_id)
        if treatment_type:
            for key, value in update_data.items():
                setattr(treatment_type, key, value)
            self.db.commit()
            self.db.refresh(treatment_type)
        return treatment_type

    def delete_treatment_type(self, type_id: int, tenant_id: UUID) -> bool:
        """Delete treatment type"""
        treatment_type = self.get_treatment_type_by_id(type_id, tenant_id)
        if treatment_type:
            self.db.delete(treatment_type)
            self.db.commit()
            return True
        return False

    def treatment_type_exists(self, type_id: int, tenant_id: UUID) -> bool:
        """Check if treatment type exists"""
        return self.db.query(TreatmentType).filter(
            and_(
                TreatmentType.id == type_id,
                TreatmentType.tenant_id == str(tenant_id)
            )
        ).first() is not None

    # ==================== TREATMENT METHODS ====================

    def create_treatment(self, treatment_data: Dict[str, Any], tenant_id: UUID) -> Treatment:
        """Create a new treatment"""
        treatment_data["tenant_id"] = str(tenant_id)
        treatment = Treatment(**treatment_data)
        self.db.add(treatment)
        self.db.commit()
        self.db.refresh(treatment)
        return treatment

    def get_treatment_by_name(self, name: str, tenant_id: UUID) -> Optional[Treatment]:
        """Get treatment by name"""
        return self.db.query(Treatment).filter(
            and_(
                Treatment.treatmentName.ilike(name),
                Treatment.tenant_id == str(tenant_id)
            )
        ).first()

    def get_all_treatments(
        self, 
        tenant_id: UUID, 
        skip: int = 0, 
        take: int = 50,
        type_id: Optional[int] = None
    ) -> Tuple[List[Treatment], int]:
        """Get all treatments with filtering and pagination"""
        query = self.db.query(Treatment).filter(Treatment.tenant_id == str(tenant_id))
        
        # Apply type filter
        if type_id:
            query = query.filter(Treatment.treatmentTypeId == type_id)
        
        # Get total count
        total = query.count()
        
        # Apply pagination and ordering
        data = query.options(
            joinedload(Treatment.treatmentType)
        ).order_by(Treatment.treatmentName).offset(skip).limit(take).all()
        
        return data, total

    def get_treatment_by_id(self, treatment_id: int, tenant_id: UUID) -> Optional[Treatment]:
        """Get treatment by ID with full relationships"""
        return self.db.query(Treatment).filter(
            and_(
                Treatment.id == treatment_id,
                Treatment.tenant_id == str(tenant_id)
            )
        ).options(
            joinedload(Treatment.treatmentType),
            joinedload(Treatment.plantTreatments).joinedload(PlantTreatment.plant).joinedload(IndividualPlant.species)
        ).first()

    def update_treatment(self, treatment_id: int, update_data: Dict[str, Any], tenant_id: UUID) -> Treatment:
        """Update treatment"""
        treatment = self.get_treatment_by_id(treatment_id, tenant_id)
        if treatment:
            for key, value in update_data.items():
                setattr(treatment, key, value)
            self.db.commit()
            self.db.refresh(treatment)
        return treatment

    def delete_treatment(self, treatment_id: int, tenant_id: UUID) -> bool:
        """Delete treatment"""
        treatment = self.get_treatment_by_id(treatment_id, tenant_id)
        if treatment:
            self.db.delete(treatment)
            self.db.commit()
            return True
        return False

    def treatment_exists(self, treatment_id: int, tenant_id: UUID) -> bool:
        """Check if treatment exists"""
        return self.db.query(Treatment).filter(
            and_(
                Treatment.id == treatment_id,
                Treatment.tenant_id == str(tenant_id)
            )
        ).first() is not None

    # ==================== PLANT TREATMENT METHODS ====================

    def create_plant_treatment(self, plant_treatment_data: Dict[str, Any], tenant_id: UUID) -> PlantTreatment:
        """Create a new plant treatment"""
        plant_treatment_data["tenant_id"] = str(tenant_id)
        plant_treatment = PlantTreatment(**plant_treatment_data)
        self.db.add(plant_treatment)
        self.db.commit()
        self.db.refresh(plant_treatment)
        return plant_treatment

    def get_all_plant_treatments(
        self, 
        tenant_id: UUID, 
        skip: int = 0, 
        take: int = 50,
        plant_id: Optional[int] = None
    ) -> Tuple[List[PlantTreatment], int]:
        """Get all plant treatments with filtering and pagination"""
        query = self.db.query(PlantTreatment).filter(
            PlantTreatment.tenant_id == str(tenant_id)
        )
        
        # Apply plant filter
        if plant_id:
            query = query.filter(PlantTreatment.individualPlantId == plant_id)
        
        # Get total count
        total = query.count()
        
        # Apply pagination and ordering
        data = query.options(
            joinedload(PlantTreatment.plant).joinedload(IndividualPlant.species),
            joinedload(PlantTreatment.treatment).joinedload(Treatment.treatmentType)
        ).order_by(desc(PlantTreatment.startDate)).offset(skip).limit(take).all()
        
        return data, total

    def get_plant_treatment_by_id(self, plant_treatment_id: int, tenant_id: UUID) -> Optional[PlantTreatment]:
        """Get plant treatment by ID with full relationships"""
        return self.db.query(PlantTreatment).filter(
            and_(
                PlantTreatment.id == plant_treatment_id,
                PlantTreatment.tenant_id == str(tenant_id)
            )
        ).options(
            joinedload(PlantTreatment.plant).joinedload(IndividualPlant.species),
            joinedload(PlantTreatment.plant).joinedload(IndividualPlant.location),
            joinedload(PlantTreatment.treatment).joinedload(Treatment.treatmentType),
            joinedload(PlantTreatment.plantDiagnosis).joinedload(PlantDiagnosis.disease)
        ).first()

    def update_plant_treatment(self, plant_treatment_id: int, update_data: Dict[str, Any], tenant_id: UUID) -> PlantTreatment:
        """Update plant treatment"""
        plant_treatment = self.get_plant_treatment_by_id(plant_treatment_id, tenant_id)
        if plant_treatment:
            for key, value in update_data.items():
                setattr(plant_treatment, key, value)
            self.db.commit()
            self.db.refresh(plant_treatment)
        return plant_treatment

    def delete_plant_treatment(self, plant_treatment_id: int, tenant_id: UUID) -> bool:
        """Delete plant treatment"""
        plant_treatment = self.get_plant_treatment_by_id(plant_treatment_id, tenant_id)
        if plant_treatment:
            self.db.delete(plant_treatment)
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

    def plant_diagnosis_exists(self, diagnosis_id: int, tenant_id: UUID) -> bool:
        """Check if plant diagnosis exists"""
        return self.db.query(PlantDiagnosis).filter(
            and_(
                PlantDiagnosis.id == diagnosis_id,
                PlantDiagnosis.tenant_id == str(tenant_id)
            )
        ).first() is not None

    # ==================== COUNT METHODS ====================

    def get_treatment_type_counts(self, treatment_type: TreatmentType, tenant_id: UUID) -> Dict[str, int]:
        """Get counts for related entities"""
        treatments_count = self.db.query(func.count(Treatment.id)).filter(
            and_(
                Treatment.treatmentTypeId == treatment_type.id,
                Treatment.tenant_id == str(tenant_id)
            )
        ).scalar() or 0
        
        return {
            "treatments": treatments_count
        }

    # ==================== DELETE PROTECTION METHODS ====================

    def check_treatment_type_has_treatments(self, type_id: int, tenant_id: UUID) -> int:
        """Check if treatment type has any treatments"""
        return self.db.query(func.count(Treatment.id)).filter(
            and_(
                Treatment.treatmentTypeId == type_id,
                Treatment.tenant_id == str(tenant_id)
            )
        ).scalar() or 0

    def check_treatment_has_applications(self, treatment_id: int, tenant_id: UUID) -> int:
        """Check if treatment has any plant applications"""
        return self.db.query(func.count(PlantTreatment.id)).filter(
            and_(
                PlantTreatment.treatmentId == treatment_id,
                PlantTreatment.tenant_id == str(tenant_id)
            )
        ).scalar() or 0

    # ==================== HELPER METHODS ====================

    def get_plant_treatment_history(self, plant_id: int, tenant_id: UUID) -> List[PlantTreatment]:
        """Get complete treatment history for a plant"""
        return self.db.query(PlantTreatment).filter(
            and_(
                PlantTreatment.individualPlantId == plant_id,
                PlantTreatment.tenant_id == str(tenant_id)
            )
        ).options(
            joinedload(PlantTreatment.treatment).joinedload(Treatment.treatmentType),
            joinedload(PlantTreatment.plantDiagnosis).joinedload(PlantDiagnosis.disease)
        ).order_by(desc(PlantTreatment.startDate)).all()

    def get_treatment_effectiveness_stats(self, treatment_id: int, tenant_id: UUID) -> Dict[str, Any]:
        """Get effectiveness statistics for a treatment"""
        applications = self.db.query(PlantTreatment).filter(
            and_(
                PlantTreatment.treatmentId == treatment_id,
                PlantTreatment.tenant_id == str(tenant_id),
                PlantTreatment.effectiveness.isnot(None)
            )
        ).all()
        
        effectiveness_distribution = {}
        for app in applications:
            effectiveness = app.effectiveness
            effectiveness_distribution[effectiveness] = effectiveness_distribution.get(effectiveness, 0) + 1
        
        return {
            "totalApplications": len(applications),
            "effectivenessDistribution": effectiveness_distribution
        }
