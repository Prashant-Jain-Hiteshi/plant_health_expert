import logging
from typing import List, Dict, Any, Optional
from uuid import UUID
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.repositories.individual_plant import IndividualPlantRepository
from app.schemas.individual_plant import (
    IndividualPlantCreate, 
    IndividualPlantUpdate, 
    IndividualPlantResponse, 
    IndividualPlantPaginatedResponse,
    IndividualPlantCount,
    PlantStatistics
)
from app.schemas.location import LocationResponse
from app.utils.exceptions import (
    TaxonomyNotFoundException,
    TaxonomyValidationException
)

logger = logging.getLogger(__name__)


class IndividualPlantService:
    def __init__(self, db: Session):
        self.db = db
        self.repository = IndividualPlantRepository(db)

    def create_individual_plant(self, data: IndividualPlantCreate, tenant_id: UUID) -> IndividualPlantResponse:
        try:
            logger.debug(f"🌱 Creating individual plant with data: {data.model_dump()}")
            logger.debug(f"🔍 Tenant ID: {tenant_id}")
            
            # Validate plant species exists
            if not self.repository.plant_species_exists(data.plantSpeciesId, tenant_id):
                raise TaxonomyValidationException(f"Plant species with ID {data.plantSpeciesId} not found")
            
            # Validate location exists if provided
            if data.locationId and not self.repository.location_exists(data.locationId, tenant_id):
                raise TaxonomyValidationException(f"Location with ID {data.locationId} not found")
            
            # Check for duplicate plant tag
            existing_plant = self.repository.get_individual_plant_by_plant_tag(data.plantTag, tenant_id)
            if existing_plant:
                raise TaxonomyValidationException(f"Individual plant with plant tag '{data.plantTag}' already exists")
            
            plant_data = data.model_dump()
            individual_plant = self.repository.create_individual_plant(plant_data, tenant_id)
            
            logger.info(f"✅ Created individual plant: {individual_plant.plantTag} (ID: {individual_plant.id})")
            return self._build_plant_response(individual_plant)
            
        except IntegrityError as e:
            logger.error(f"❌ IntegrityError creating individual plant: {str(e)}")
            logger.error(f"❌ Individual plant data: {data.model_dump()}")
            logger.error(f"❌ Tenant ID: {tenant_id}")
            import traceback
            logger.error(f"❌ Full IntegrityError traceback: {traceback.format_exc()}")
            raise TaxonomyValidationException(f"Individual plant with plant tag '{data.plantTag}' already exists or invalid species/location ID")
        except Exception as e:
            logger.error(f"❌ Unexpected error creating individual plant: {str(e)}")
            logger.error(f"❌ Exception type: {type(e).__name__}")
            logger.error(f"❌ Individual plant data: {data.model_dump()}")
            import traceback
            logger.error(f"❌ Full traceback: {traceback.format_exc()}")
            raise

    def find_all_individual_plants(
        self, 
        tenant_id: UUID, 
        skip: int = 0, 
        take: int = 50, 
        search: Optional[str] = None,
        species_id: Optional[int] = None,
        location_id: Optional[int] = None,
        health_status: Optional[str] = None
    ) -> IndividualPlantPaginatedResponse:
        try:
            logger.debug(f"🔍 Fetching individual plants - skip: {skip}, take: {take}, search: {search}")
            logger.debug(f"🔍 Filters - speciesId: {species_id}, locationId: {location_id}, healthStatus: {health_status}")
            
            data, total = self.repository.get_all_individual_plants(
                tenant_id, skip, take, search, species_id, location_id, health_status
            )
            
            # Build response data with relationships and counts
            plant_responses = []
            for plant in data:
                plant_responses.append(self._build_plant_response(plant))
            
            # Calculate pagination info (matches NestJS format exactly)
            page = (skip // take) + 1 if take > 0 else 1
            total_pages = (total + take - 1) // take if take > 0 else 1
            
            logger.info(f"✅ Found {len(plant_responses)} individual plants (total: {total})")
            
            return IndividualPlantPaginatedResponse(
                data=plant_responses,
                total=total,
                page=page,
                pageSize=take,
                totalPages=total_pages
            )
            
        except Exception as e:
            logger.error(f"❌ Error fetching individual plants: {str(e)}")
            import traceback
            logger.error(f"❌ Full traceback: {traceback.format_exc()}")
            raise

    def find_individual_plant_by_id(self, plant_id: int, tenant_id: UUID) -> IndividualPlantResponse:
        try:
            logger.debug(f"🔍 Fetching individual plant ID: {plant_id}")
            
            individual_plant = self.repository.get_individual_plant_by_id(plant_id, tenant_id)
            if not individual_plant:
                raise TaxonomyNotFoundException(f"Individual plant with ID {plant_id} not found")
            
            logger.info(f"✅ Found individual plant: {individual_plant.plantTag}")
            return self._build_plant_response(individual_plant)
            
        except Exception as e:
            logger.error(f"❌ Error fetching individual plant {plant_id}: {str(e)}")
            raise

    def update_individual_plant(self, plant_id: int, data: IndividualPlantUpdate, tenant_id: UUID) -> IndividualPlantResponse:
        try:
            logger.debug(f"🔄 Updating individual plant {plant_id} with data: {data.model_dump(exclude_unset=True)}")
            
            # Check if plant exists
            existing_plant = self.repository.get_individual_plant_by_id(plant_id, tenant_id)
            if not existing_plant:
                raise TaxonomyNotFoundException(f"Individual plant with ID {plant_id} not found")
            
            # Validate plant species exists if being updated
            if data.plantSpeciesId is not None:
                if not self.repository.plant_species_exists(data.plantSpeciesId, tenant_id):
                    raise TaxonomyValidationException(f"Plant species with ID {data.plantSpeciesId} not found")
            
            # Validate location exists if being updated
            if data.locationId is not None:
                if not self.repository.location_exists(data.locationId, tenant_id):
                    raise TaxonomyValidationException(f"Location with ID {data.locationId} not found")
            
            # Check for duplicate plant tag if being updated
            if data.plantTag:
                existing_with_tag = self.repository.get_individual_plant_by_plant_tag(data.plantTag, tenant_id)
                if existing_with_tag and existing_with_tag.id != plant_id:
                    raise TaxonomyValidationException(f"Individual plant with plant tag '{data.plantTag}' already exists")
            
            update_data = data.model_dump(exclude_unset=True)
            individual_plant = self.repository.update_individual_plant(plant_id, update_data, tenant_id)
            
            logger.info(f"✅ Updated individual plant: {individual_plant.plantTag} (ID: {individual_plant.id})")
            return self._build_plant_response(individual_plant)
            
        except IntegrityError as e:
            logger.error(f"❌ IntegrityError updating individual plant: {str(e)}")
            raise TaxonomyValidationException(f"Individual plant with plant tag '{data.plantTag}' already exists or invalid species/location ID")
        except Exception as e:
            logger.error(f"❌ Error updating individual plant {plant_id}: {str(e)}")
            raise

    def delete_individual_plant(self, plant_id: int, tenant_id: UUID) -> Dict[str, Any]:
        try:
            logger.debug(f"🗑️ Deleting individual plant ID: {plant_id}")
            
            # Check if plant exists
            existing_plant = self.repository.get_individual_plant_by_id(plant_id, tenant_id)
            if not existing_plant:
                raise TaxonomyNotFoundException(f"Individual plant with ID {plant_id} not found")
            
            success = self.repository.delete_individual_plant(plant_id, tenant_id)
            if not success:
                raise TaxonomyNotFoundException(f"Individual plant with ID {plant_id} not found")
            
            logger.info(f"✅ Deleted individual plant ID: {plant_id}")
            return {"message": "Individual plant deleted successfully"}
            
        except Exception as e:
            logger.error(f"❌ Error deleting individual plant {plant_id}: {str(e)}")
            raise

    def get_plant_statistics(self, tenant_id: UUID) -> PlantStatistics:
        try:
            logger.debug(f"📊 Fetching plant statistics for tenant: {tenant_id}")
            
            stats = self.repository.get_plant_statistics(tenant_id)
            
            logger.info(f"✅ Retrieved plant statistics: {stats['totalIndividualPlants']} plants, {stats['totalSpecies']} species")
            return PlantStatistics(**stats)
            
        except Exception as e:
            logger.error(f"❌ Error fetching plant statistics: {str(e)}")
            import traceback
            logger.error(f"❌ Full traceback: {traceback.format_exc()}")
            raise

    def _build_plant_response(self, individual_plant) -> IndividualPlantResponse:
        """Build IndividualPlantResponse with proper relationships and counts"""
        
        # Get counts for related entities
        counts = self.repository.get_individual_plant_counts(individual_plant)
        
        # Convert to response format
        response_data = {
            "id": individual_plant.id,
            "plantSpeciesId": individual_plant.plantSpeciesId,
            "locationId": individual_plant.locationId,
            "plantTag": individual_plant.plantTag,
            "plantName": individual_plant.plantName,
            "plantingDate": individual_plant.plantingDate,
            "acquisitionSource": individual_plant.acquisitionSource,
            "healthStatus": individual_plant.healthStatus.value if individual_plant.healthStatus else "HEALTHY",
            "notes": individual_plant.notes,
            "createdAt": individual_plant.createdAt,
            "updatedAt": individual_plant.updatedAt,
            "_count": IndividualPlantCount(**counts)
        }
        
        # Add species relationship if loaded
        if hasattr(individual_plant, 'species') and individual_plant.species:
            from app.schemas.plant_species import PlantSpeciesResponse
            response_data["species"] = PlantSpeciesResponse.model_validate(individual_plant.species)
        
        # Add location relationship if loaded (placeholder)
        if individual_plant.locationId:
            from datetime import datetime
            response_data["location"] = LocationResponse(
                id=individual_plant.locationId,
                name=f"Location {individual_plant.locationId}",  # Placeholder
                createdAt=datetime.now(),  # Add required field
                updatedAt=datetime.now()   # Add required field
            )
        
        return IndividualPlantResponse(**response_data)
