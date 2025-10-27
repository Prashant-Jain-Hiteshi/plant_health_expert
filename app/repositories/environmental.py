import logging
from typing import List, Optional, Tuple, Dict, Any
from uuid import UUID
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import and_, or_, func, desc
from sqlalchemy.exc import IntegrityError

from app.models.environmental_factor import EnvironmentalFactor
from app.models.plant_environmental_requirement import PlantEnvironmentalRequirement
from app.models.environmental_measurement import EnvironmentalMeasurement
from app.models.plant_species import PlantSpecies
from app.models.location import Location

logger = logging.getLogger(__name__)


class EnvironmentalRepository:
    def __init__(self, db: Session):
        self.db = db

    # ==================== ENVIRONMENTAL FACTOR METHODS ====================

    def create_environmental_factor(self, factor_data: Dict[str, Any], tenant_id: UUID) -> EnvironmentalFactor:
        """Create a new environmental factor"""
        factor_data["tenant_id"] = str(tenant_id)
        factor = EnvironmentalFactor(**factor_data)
        self.db.add(factor)
        self.db.commit()
        self.db.refresh(factor)
        return factor

    def get_environmental_factor_by_name(self, name: str, tenant_id: UUID) -> Optional[EnvironmentalFactor]:
        """Get environmental factor by name"""
        return self.db.query(EnvironmentalFactor).filter(
            and_(
                EnvironmentalFactor.factorName.ilike(name),
                EnvironmentalFactor.tenant_id == str(tenant_id)
            )
        ).first()

    def get_all_environmental_factors(self, tenant_id: UUID) -> List[EnvironmentalFactor]:
        """Get all environmental factors for a tenant"""
        return self.db.query(EnvironmentalFactor).filter(
            EnvironmentalFactor.tenant_id == str(tenant_id)
        ).order_by(EnvironmentalFactor.factorName).all()

    def get_environmental_factor_by_id(self, factor_id: int, tenant_id: UUID) -> Optional[EnvironmentalFactor]:
        """Get environmental factor by ID"""
        return self.db.query(EnvironmentalFactor).filter(
            and_(
                EnvironmentalFactor.id == factor_id,
                EnvironmentalFactor.tenant_id == str(tenant_id)
            )
        ).first()

    def update_environmental_factor(self, factor_id: int, update_data: Dict[str, Any], tenant_id: UUID) -> EnvironmentalFactor:
        """Update environmental factor"""
        factor = self.get_environmental_factor_by_id(factor_id, tenant_id)
        if factor:
            for key, value in update_data.items():
                setattr(factor, key, value)
            self.db.commit()
            self.db.refresh(factor)
        return factor

    def delete_environmental_factor(self, factor_id: int, tenant_id: UUID) -> bool:
        """Delete environmental factor"""
        factor = self.get_environmental_factor_by_id(factor_id, tenant_id)
        if factor:
            self.db.delete(factor)
            self.db.commit()
            return True
        return False

    def environmental_factor_exists(self, factor_id: int, tenant_id: UUID) -> bool:
        """Check if environmental factor exists"""
        return self.db.query(EnvironmentalFactor).filter(
            and_(
                EnvironmentalFactor.id == factor_id,
                EnvironmentalFactor.tenant_id == str(tenant_id)
            )
        ).first() is not None

    # ==================== PLANT ENVIRONMENTAL REQUIREMENT METHODS ====================

    def create_plant_environmental_requirement(self, requirement_data: Dict[str, Any], tenant_id: UUID) -> PlantEnvironmentalRequirement:
        """Create a new plant environmental requirement"""
        requirement_data["tenant_id"] = str(tenant_id)
        requirement = PlantEnvironmentalRequirement(**requirement_data)
        self.db.add(requirement)
        self.db.commit()
        self.db.refresh(requirement)
        return requirement

    def get_requirements_by_species(self, species_id: int, tenant_id: UUID) -> List[PlantEnvironmentalRequirement]:
        """Get all environmental requirements for a plant species"""
        return self.db.query(PlantEnvironmentalRequirement).filter(
            and_(
                PlantEnvironmentalRequirement.plantSpeciesId == species_id,
                PlantEnvironmentalRequirement.tenant_id == str(tenant_id)
            )
        ).options(
            joinedload(PlantEnvironmentalRequirement.environmentalFactor)
        ).all()

    def get_requirement_by_id(self, requirement_id: int, tenant_id: UUID) -> Optional[PlantEnvironmentalRequirement]:
        """Get plant environmental requirement by ID"""
        return self.db.query(PlantEnvironmentalRequirement).filter(
            and_(
                PlantEnvironmentalRequirement.id == requirement_id,
                PlantEnvironmentalRequirement.tenant_id == str(tenant_id)
            )
        ).options(
            joinedload(PlantEnvironmentalRequirement.species),
            joinedload(PlantEnvironmentalRequirement.environmentalFactor)
        ).first()

    def update_plant_environmental_requirement(self, requirement_id: int, update_data: Dict[str, Any], tenant_id: UUID) -> PlantEnvironmentalRequirement:
        """Update plant environmental requirement"""
        requirement = self.get_requirement_by_id(requirement_id, tenant_id)
        if requirement:
            for key, value in update_data.items():
                setattr(requirement, key, value)
            self.db.commit()
            self.db.refresh(requirement)
        return requirement

    def delete_plant_environmental_requirement(self, requirement_id: int, tenant_id: UUID) -> bool:
        """Delete plant environmental requirement"""
        requirement = self.get_requirement_by_id(requirement_id, tenant_id)
        if requirement:
            self.db.delete(requirement)
            self.db.commit()
            return True
        return False

    def get_all_requirements(self, tenant_id: UUID, skip: int = 0, take: int = 50, species_id: Optional[int] = None, factor_id: Optional[int] = None) -> tuple[List[PlantEnvironmentalRequirement], int]:
        """Get paginated plant environmental requirements with filtering"""
        
        # Base query with tenant filter
        query = self.db.query(PlantEnvironmentalRequirement).filter(
            PlantEnvironmentalRequirement.tenant_id == str(tenant_id)
        )
        
        # Add filtering
        if species_id:
            query = query.filter(PlantEnvironmentalRequirement.plantSpeciesId == species_id)
        if factor_id:
            query = query.filter(PlantEnvironmentalRequirement.environmentalFactorId == factor_id)
        
        # Get total count for pagination
        total = query.count()
        
        # Apply pagination and ordering with relationships
        data = query.options(
            joinedload(PlantEnvironmentalRequirement.species),
            joinedload(PlantEnvironmentalRequirement.environmentalFactor)
        ).order_by(PlantEnvironmentalRequirement.id.desc()).offset(skip).limit(take).all()
        
        return data, total

    # ==================== ENVIRONMENTAL MEASUREMENT METHODS ====================

    def create_environmental_measurement(self, measurement_data: Dict[str, Any], tenant_id: UUID) -> EnvironmentalMeasurement:
        """Create a new environmental measurement"""
        measurement_data["tenant_id"] = str(tenant_id)
        measurement = EnvironmentalMeasurement(**measurement_data)
        self.db.add(measurement)
        self.db.commit()
        self.db.refresh(measurement)
        return measurement

    def get_all_environmental_measurements(
        self, 
        tenant_id: UUID, 
        skip: int = 0, 
        take: int = 50,
        location_id: Optional[int] = None,
        factor_id: Optional[int] = None
    ) -> Tuple[List[EnvironmentalMeasurement], int]:
        """Get all environmental measurements with filtering and pagination"""
        query = self.db.query(EnvironmentalMeasurement).filter(
            EnvironmentalMeasurement.tenant_id == str(tenant_id)
        )
        
        # Apply filters
        if location_id:
            query = query.filter(EnvironmentalMeasurement.locationId == location_id)
        if factor_id:
            query = query.filter(EnvironmentalMeasurement.environmentalFactorId == factor_id)
        
        # Get total count
        total = query.count()
        
        # Apply pagination and ordering
        data = query.options(
            joinedload(EnvironmentalMeasurement.location),
            joinedload(EnvironmentalMeasurement.environmentalFactor)
        ).order_by(desc(EnvironmentalMeasurement.measurementTime)).offset(skip).limit(take).all()
        
        return data, total

    def get_environmental_measurement_by_id(self, measurement_id: int, tenant_id: UUID) -> Optional[EnvironmentalMeasurement]:
        """Get environmental measurement by ID"""
        return self.db.query(EnvironmentalMeasurement).filter(
            and_(
                EnvironmentalMeasurement.id == measurement_id,
                EnvironmentalMeasurement.tenant_id == str(tenant_id)
            )
        ).options(
            joinedload(EnvironmentalMeasurement.location),
            joinedload(EnvironmentalMeasurement.environmentalFactor)
        ).first()

    def delete_environmental_measurement(self, measurement_id: int, tenant_id: UUID) -> bool:
        """Delete environmental measurement"""
        measurement = self.get_environmental_measurement_by_id(measurement_id, tenant_id)
        if measurement:
            self.db.delete(measurement)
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

    def location_exists(self, location_id: int, tenant_id: UUID) -> bool:
        """Check if location exists"""
        return self.db.query(Location).filter(
            and_(
                Location.id == location_id,
                Location.tenant_id == str(tenant_id)
            )
        ).first() is not None

    # ==================== COUNT METHODS ====================

    def get_environmental_factor_counts(self, factor: EnvironmentalFactor, tenant_id: UUID) -> Dict[str, int]:
        """Get counts for related entities"""
        measurements_count = self.db.query(func.count(EnvironmentalMeasurement.id)).filter(
            and_(
                EnvironmentalMeasurement.environmentalFactorId == factor.id,
                EnvironmentalMeasurement.tenant_id == str(tenant_id)
            )
        ).scalar() or 0
        
        requirements_count = self.db.query(func.count(PlantEnvironmentalRequirement.id)).filter(
            and_(
                PlantEnvironmentalRequirement.environmentalFactorId == factor.id,
                PlantEnvironmentalRequirement.tenant_id == str(tenant_id)
            )
        ).scalar() or 0
        
        return {
            "measurements": measurements_count,
            "requirements": requirements_count
        }
