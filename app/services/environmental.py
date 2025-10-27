import logging
from typing import List, Dict, Any, Optional
from uuid import UUID
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.repositories.environmental import EnvironmentalRepository
from app.schemas.environmental import (
    CreateEnvironmentalFactorDto, UpdateEnvironmentalFactorDto, EnvironmentalFactorResponse,
    EnvironmentalFactorCount, EnvironmentalFactorPaginatedResponse,
    CreatePlantEnvironmentalRequirementDto, UpdatePlantEnvironmentalRequirementDto, 
    PlantEnvironmentalRequirementResponse,
    CreateEnvironmentalMeasurementDto, EnvironmentalMeasurementResponse,
    EnvironmentalMeasurementPaginatedResponse
)
from app.utils.exceptions import (
    TaxonomyNotFoundException,
    TaxonomyValidationException
)

logger = logging.getLogger(__name__)


class EnvironmentalService:
    def __init__(self, db: Session):
        self.db = db
        self.repository = EnvironmentalRepository(db)

    # ==================== ENVIRONMENTAL FACTOR METHODS ====================

    def create_factor(self, data: CreateEnvironmentalFactorDto, tenant_id: UUID) -> EnvironmentalFactorResponse:
        try:
            logger.debug(f"🌡️ Creating environmental factor with data: {data.model_dump()}")
            
            # Validate input data
            if not data.factorName or data.factorName.strip() == '':
                raise TaxonomyValidationException('Factor name is required and cannot be empty')
            
            if data.unit and data.unit.strip() == '':
                raise TaxonomyValidationException('Unit cannot be empty if provided')
            
            # Check for duplicate factor name
            existing_factor = self.repository.get_environmental_factor_by_name(data.factorName.strip(), tenant_id)
            if existing_factor:
                raise TaxonomyValidationException(f"Environmental factor with name '{data.factorName}' already exists")
            
            # Clean the data
            factor_data = data.model_dump()
            factor_data['factorName'] = factor_data['factorName'].strip()
            if factor_data.get('unit'):
                factor_data['unit'] = factor_data['unit'].strip()
            
            factor = self.repository.create_environmental_factor(factor_data, tenant_id)
            
            logger.info(f"✅ Created environmental factor: {factor.factorName} (ID: {factor.id})")
            return self._build_factor_response(factor, tenant_id)
            
        except IntegrityError as e:
            logger.error(f"❌ IntegrityError creating environmental factor: {str(e)}")
            raise TaxonomyValidationException(f"Environmental factor with name '{data.factorName}' already exists")
        except Exception as e:
            logger.error(f"❌ Error creating environmental factor: {str(e)}")
            raise

    def find_all_factors(self, tenant_id: UUID) -> List[EnvironmentalFactorResponse]:
        try:
            factors = self.repository.get_all_environmental_factors(tenant_id)
            return [self._build_factor_response(factor, tenant_id) for factor in factors]
        except Exception as e:
            logger.error(f"❌ Error fetching environmental factors: {str(e)}")
            raise

    def find_factor_by_id(self, factor_id: int, tenant_id: UUID) -> EnvironmentalFactorResponse:
        try:
            factor = self.repository.get_environmental_factor_by_id(factor_id, tenant_id)
            if not factor:
                raise TaxonomyNotFoundException(f"Environmental factor with ID {factor_id} not found")
            return self._build_factor_response(factor, tenant_id, include_requirements=True)
        except Exception as e:
            logger.error(f"❌ Error fetching environmental factor {factor_id}: {str(e)}")
            raise

    def update_factor(self, factor_id: int, data: UpdateEnvironmentalFactorDto, tenant_id: UUID) -> EnvironmentalFactorResponse:
        try:
            existing_factor = self.repository.get_environmental_factor_by_id(factor_id, tenant_id)
            if not existing_factor:
                raise TaxonomyNotFoundException(f"Environmental factor with ID {factor_id} not found")
            
            update_data = data.model_dump(exclude_unset=True)
            factor = self.repository.update_environmental_factor(factor_id, update_data, tenant_id)
            
            logger.info(f"✅ Updated environmental factor: {factor.factorName} (ID: {factor.id})")
            return self._build_factor_response(factor, tenant_id)
        except Exception as e:
            logger.error(f"❌ Error updating environmental factor {factor_id}: {str(e)}")
            raise

    def delete_factor(self, factor_id: int, tenant_id: UUID) -> Dict[str, Any]:
        try:
            existing_factor = self.repository.get_environmental_factor_by_id(factor_id, tenant_id)
            if not existing_factor:
                raise TaxonomyNotFoundException(f"Environmental factor with ID {factor_id} not found")
            
            success = self.repository.delete_environmental_factor(factor_id, tenant_id)
            if not success:
                raise TaxonomyNotFoundException(f"Environmental factor with ID {factor_id} not found")
            
            logger.info(f"✅ Deleted environmental factor ID: {factor_id}")
            return {"message": "Environmental factor deleted successfully"}
        except Exception as e:
            logger.error(f"❌ Error deleting environmental factor {factor_id}: {str(e)}")
            raise

    # ==================== ENVIRONMENTAL MEASUREMENT METHODS ====================

    def create_measurement(self, data: CreateEnvironmentalMeasurementDto, tenant_id: UUID) -> EnvironmentalMeasurementResponse:
        try:
            logger.debug(f"📊 Creating environmental measurement with data: {data.model_dump()}")
            
            # Validate environmental factor exists
            if not self.repository.environmental_factor_exists(data.environmentalFactorId, tenant_id):
                raise TaxonomyValidationException(f"Environmental factor with ID {data.environmentalFactorId} not found")
            
            # Validate location exists if provided
            if data.locationId and not self.repository.location_exists(data.locationId, tenant_id):
                raise TaxonomyValidationException(f"Location with ID {data.locationId} not found")
            
            measurement_data = data.model_dump()
            measurement = self.repository.create_environmental_measurement(measurement_data, tenant_id)
            
            logger.info(f"✅ Created environmental measurement: Factor {measurement.environmentalFactorId}, Value {measurement.measurementValue}")
            return self._build_measurement_response(measurement)
            
        except Exception as e:
            logger.error(f"❌ Error creating environmental measurement: {str(e)}")
            raise

    def find_all_measurements(
        self, 
        tenant_id: UUID, 
        skip: int = 0, 
        take: int = 50,
        location_id: Optional[int] = None,
        factor_id: Optional[int] = None
    ) -> EnvironmentalMeasurementPaginatedResponse:
        try:
            logger.debug(f"🔍 Fetching measurements - skip: {skip}, take: {take}, location: {location_id}, factor: {factor_id}")
            
            data, total = self.repository.get_all_environmental_measurements(
                tenant_id, skip, take, location_id, factor_id
            )
            
            measurement_responses = [self._build_measurement_response(measurement) for measurement in data]
            
            page = (skip // take) + 1 if take > 0 else 1
            total_pages = (total + take - 1) // take if take > 0 else 1
            
            logger.info(f"✅ Found {len(measurement_responses)} measurements (total: {total})")
            
            return EnvironmentalMeasurementPaginatedResponse(
                data=measurement_responses,
                total=total,
                page=page,
                pageSize=take,
                totalPages=total_pages
            )
        except Exception as e:
            logger.error(f"❌ Error fetching environmental measurements: {str(e)}")
            raise

    def find_measurement_by_id(self, measurement_id: int, tenant_id: UUID) -> EnvironmentalMeasurementResponse:
        try:
            measurement = self.repository.get_environmental_measurement_by_id(measurement_id, tenant_id)
            if not measurement:
                raise TaxonomyNotFoundException(f"Environmental measurement with ID {measurement_id} not found")
            return self._build_measurement_response(measurement)
        except Exception as e:
            logger.error(f"❌ Error fetching environmental measurement {measurement_id}: {str(e)}")
            raise

    def delete_measurement(self, measurement_id: int, tenant_id: UUID) -> Dict[str, Any]:
        try:
            existing_measurement = self.repository.get_environmental_measurement_by_id(measurement_id, tenant_id)
            if not existing_measurement:
                raise TaxonomyNotFoundException(f"Environmental measurement with ID {measurement_id} not found")
            
            success = self.repository.delete_environmental_measurement(measurement_id, tenant_id)
            if not success:
                raise TaxonomyNotFoundException(f"Environmental measurement with ID {measurement_id} not found")
            
            logger.info(f"✅ Deleted environmental measurement ID: {measurement_id}")
            return {"message": "Environmental measurement deleted successfully"}
        except Exception as e:
            logger.error(f"❌ Error deleting environmental measurement {measurement_id}: {str(e)}")
            raise

    # ==================== PLANT ENVIRONMENTAL REQUIREMENT METHODS ====================

    def create_requirement(self, data: CreatePlantEnvironmentalRequirementDto, tenant_id: UUID) -> PlantEnvironmentalRequirementResponse:
        try:
            logger.debug(f"🌱 Creating plant environmental requirement with data: {data.model_dump()}")
            
            # Validate plant species exists
            if not self.repository.plant_species_exists(data.plantSpeciesId, tenant_id):
                raise TaxonomyValidationException(f"Plant species with ID {data.plantSpeciesId} not found")
            
            # Validate environmental factor exists
            if not self.repository.environmental_factor_exists(data.environmentalFactorId, tenant_id):
                raise TaxonomyValidationException(f"Environmental factor with ID {data.environmentalFactorId} not found")
            
            requirement_data = data.model_dump()
            requirement = self.repository.create_plant_environmental_requirement(requirement_data, tenant_id)
            
            logger.info(f"✅ Created plant environmental requirement: Species {requirement.plantSpeciesId}, Factor {requirement.environmentalFactorId}")
            return self._build_requirement_response(requirement)
            
        except IntegrityError as e:
            logger.error(f"❌ IntegrityError creating plant environmental requirement: {str(e)}")
            raise TaxonomyValidationException(f"Environmental requirement already exists for this species and factor combination")
        except Exception as e:
            logger.error(f"❌ Error creating plant environmental requirement: {str(e)}")
            raise

    def find_all_requirements(self, tenant_id: UUID, skip: int = 0, take: int = 50, species_id: Optional[int] = None, factor_id: Optional[int] = None):
        try:
            logger.debug(f"🔍 Fetching plant environmental requirements - skip: {skip}, take: {take}, speciesId: {species_id}, factorId: {factor_id}")
            
            data, total = self.repository.get_all_requirements(tenant_id, skip, take, species_id, factor_id)
            
            # Build response data with relationships
            requirement_responses = []
            for requirement in data:
                requirement_responses.append(self._build_requirement_response(requirement))
            
            # Calculate pagination info (matches NestJS format exactly)
            page = (skip // take) + 1 if take > 0 else 1
            total_pages = (total + take - 1) // take if take > 0 else 1
            
            logger.info(f"✅ Found {len(requirement_responses)} plant environmental requirements (total: {total})")
            
            return {
                "data": requirement_responses,
                "total": total,
                "page": page,
                "pageSize": take,
                "totalPages": total_pages
            }
            
        except Exception as e:
            logger.error(f"❌ Error fetching plant environmental requirements: {str(e)}")
            raise

    def find_requirements_by_species(self, species_id: int, tenant_id: UUID) -> List[PlantEnvironmentalRequirementResponse]:
        try:
            requirements = self.repository.get_requirements_by_species(species_id, tenant_id)
            return [self._build_requirement_response(requirement) for requirement in requirements]
        except Exception as e:
            logger.error(f"❌ Error fetching requirements for species {species_id}: {str(e)}")
            raise

    def find_requirement_by_id(self, requirement_id: int, tenant_id: UUID) -> PlantEnvironmentalRequirementResponse:
        try:
            requirement = self.repository.get_requirement_by_id(requirement_id, tenant_id)
            if not requirement:
                raise TaxonomyNotFoundException(f"Plant environmental requirement with ID {requirement_id} not found")
            return self._build_requirement_response(requirement)
        except Exception as e:
            logger.error(f"❌ Error fetching plant environmental requirement {requirement_id}: {str(e)}")
            raise

    def update_requirement(self, requirement_id: int, data: UpdatePlantEnvironmentalRequirementDto, tenant_id: UUID) -> PlantEnvironmentalRequirementResponse:
        try:
            existing_requirement = self.repository.get_requirement_by_id(requirement_id, tenant_id)
            if not existing_requirement:
                raise TaxonomyNotFoundException(f"Plant environmental requirement with ID {requirement_id} not found")
            
            update_data = data.model_dump(exclude_unset=True)
            requirement = self.repository.update_plant_environmental_requirement(requirement_id, update_data, tenant_id)
            
            logger.info(f"✅ Updated plant environmental requirement ID: {requirement.id}")
            return self._build_requirement_response(requirement)
        except Exception as e:
            logger.error(f"❌ Error updating plant environmental requirement {requirement_id}: {str(e)}")
            raise

    def delete_requirement(self, requirement_id: int, tenant_id: UUID) -> Dict[str, Any]:
        try:
            existing_requirement = self.repository.get_requirement_by_id(requirement_id, tenant_id)
            if not existing_requirement:
                raise TaxonomyNotFoundException(f"Plant environmental requirement with ID {requirement_id} not found")
            
            success = self.repository.delete_plant_environmental_requirement(requirement_id, tenant_id)
            if not success:
                raise TaxonomyNotFoundException(f"Plant environmental requirement with ID {requirement_id} not found")
            
            logger.info(f"✅ Deleted plant environmental requirement ID: {requirement_id}")
            return {"message": "Plant environmental requirement deleted successfully"}
        except Exception as e:
            logger.error(f"❌ Error deleting plant environmental requirement {requirement_id}: {str(e)}")
            raise

    # ==================== HELPER METHODS ====================

    def _build_factor_response(self, factor, tenant_id: UUID, include_requirements: bool = False) -> EnvironmentalFactorResponse:
        """Build EnvironmentalFactorResponse with proper counts"""
        counts = self.repository.get_environmental_factor_counts(factor, tenant_id)
        
        response_data = {
            "id": factor.id,
            "factorName": factor.factorName,
            "description": factor.description,
            "unit": factor.unit,
            "category": factor.category,
            "createdAt": factor.createdAt,
            "updatedAt": factor.updatedAt,
            "_count": EnvironmentalFactorCount(**counts)
        }
        
        return EnvironmentalFactorResponse(**response_data)

    def _build_measurement_response(self, measurement) -> EnvironmentalMeasurementResponse:
        """Build EnvironmentalMeasurementResponse with relationships"""
        response_data = {
            "id": measurement.id,
            "locationId": measurement.locationId,
            "environmentalFactorId": measurement.environmentalFactorId,
            "measurementValue": float(measurement.measurementValue),
            "measurementTime": measurement.measurementTime,
            "notes": measurement.notes,
            "createdAt": measurement.createdAt,
            "updatedAt": measurement.updatedAt
        }
        
        # Add location info if available
        if hasattr(measurement, 'location') and measurement.location:
            response_data["location"] = {
                "id": measurement.location.id,
                "name": measurement.location.name,
                "description": measurement.location.description
            }
        
        # Add environmental factor info if available
        if hasattr(measurement, 'environmentalFactor') and measurement.environmentalFactor:
            response_data["environmentalFactor"] = {
                "id": measurement.environmentalFactor.id,
                "factorName": measurement.environmentalFactor.factorName,
                "unit": measurement.environmentalFactor.unit,
                "category": measurement.environmentalFactor.category
            }
        
        return EnvironmentalMeasurementResponse(**response_data)

    def _build_requirement_response(self, requirement) -> PlantEnvironmentalRequirementResponse:
        """Build PlantEnvironmentalRequirementResponse with relationships"""
        response_data = {
            "id": requirement.id,
            "plantSpeciesId": requirement.plantSpeciesId,
            "environmentalFactorId": requirement.environmentalFactorId,
            "minValue": float(requirement.minValue) if requirement.minValue is not None else None,
            "maxValue": float(requirement.maxValue) if requirement.maxValue is not None else None,
            "optimalValue": float(requirement.optimalValue) if requirement.optimalValue is not None else None,
            "notes": requirement.notes,
            "createdAt": requirement.createdAt,
            "updatedAt": requirement.updatedAt
        }
        
        # Add species info if available
        if hasattr(requirement, 'species') and requirement.species:
            response_data["species"] = {
                "id": requirement.species.id,
                "scientificName": requirement.species.scientificName,
                "commonName": requirement.species.commonName
            }
        
        # Add environmental factor info if available
        if hasattr(requirement, 'environmentalFactor') and requirement.environmentalFactor:
            response_data["environmentalFactor"] = {
                "id": requirement.environmentalFactor.id,
                "factorName": requirement.environmentalFactor.factorName,
                "unit": requirement.environmentalFactor.unit,
                "category": requirement.environmentalFactor.category
            }
        
        return PlantEnvironmentalRequirementResponse(**response_data)
