import logging
from typing import List, Dict, Any, Optional
from uuid import UUID
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.repositories.plant_species import PlantSpeciesRepository
from app.schemas.plant_species import (
    PlantSpeciesCreate, 
    PlantSpeciesUpdate, 
    PlantSpeciesResponse, 
    PlantSpeciesPaginatedResponse,
    PlantSpeciesCount
)
from app.utils.exceptions import (
    TaxonomyNotFoundException,
    TaxonomyValidationException
)

logger = logging.getLogger(__name__)


class PlantSpeciesService:
    def __init__(self, db: Session):
        self.db = db
        self.repository = PlantSpeciesRepository(db)

    def create_plant_species(self, data: PlantSpeciesCreate, tenant_id: UUID) -> PlantSpeciesResponse:
        try:
            logger.debug(f"🌱 Creating plant species with data: {data.model_dump()}")
            logger.debug(f"🔍 Tenant ID: {tenant_id}")
            
            # Validate genus exists if provided
            if data.genusId:
                if not self.repository.genus_exists(data.genusId, tenant_id):
                    raise TaxonomyValidationException(f"Genus with ID {data.genusId} not found")
            
            # Check for duplicate scientific name
            existing_species = self.repository.get_plant_species_by_scientific_name(data.scientificName, tenant_id)
            if existing_species:
                raise TaxonomyValidationException(f"Plant species with scientific name '{data.scientificName}' already exists")
            
            species_data = data.model_dump()
            plant_species = self.repository.create_plant_species(species_data, tenant_id)
            
            logger.info(f"✅ Created plant species: {plant_species.scientificName} (ID: {plant_species.id})")
            return self._build_species_response(plant_species)
            
        except IntegrityError as e:
            logger.error(f"❌ IntegrityError creating plant species: {str(e)}")
            logger.error(f"❌ Plant species data: {data.model_dump()}")
            logger.error(f"❌ Tenant ID: {tenant_id}")
            import traceback
            logger.error(f"❌ Full IntegrityError traceback: {traceback.format_exc()}")
            raise TaxonomyValidationException(f"Plant species with scientific name '{data.scientificName}' already exists or invalid genus ID")
        except Exception as e:
            logger.error(f"❌ Unexpected error creating plant species: {str(e)}")
            logger.error(f"❌ Exception type: {type(e).__name__}")
            logger.error(f"❌ Plant species data: {data.model_dump()}")
            import traceback
            logger.error(f"❌ Full traceback: {traceback.format_exc()}")
            raise

    def find_all_plant_species(
        self, 
        tenant_id: UUID, 
        skip: int = 0, 
        take: int = 50, 
        search: Optional[str] = None
    ) -> PlantSpeciesPaginatedResponse:
        try:
            logger.debug(f"🔍 Fetching plant species - skip: {skip}, take: {take}, search: {search}")
            
            data, total = self.repository.get_all_plant_species(tenant_id, skip, take, search)
            
            # Build response data with relationships and counts
            species_responses = []
            for species in data:
                species_responses.append(self._build_species_response(species))
            
            # Calculate pagination info (matches NestJS format exactly)
            page = (skip // take) + 1 if take > 0 else 1
            total_pages = (total + take - 1) // take if take > 0 else 1
            
            logger.info(f"✅ Found {len(species_responses)} plant species (total: {total})")
            
            return PlantSpeciesPaginatedResponse(
                data=species_responses,
                total=total,
                page=page,
                pageSize=take,
                totalPages=total_pages
            )
            
        except Exception as e:
            logger.error(f"❌ Error fetching plant species: {str(e)}")
            import traceback
            logger.error(f"❌ Full traceback: {traceback.format_exc()}")
            raise

    def find_plant_species_by_id(self, species_id: int, tenant_id: UUID) -> PlantSpeciesResponse:
        try:
            logger.debug(f"🔍 Fetching plant species ID: {species_id}")
            
            plant_species = self.repository.get_plant_species_by_id(species_id, tenant_id)
            if not plant_species:
                raise TaxonomyNotFoundException(f"Plant species with ID {species_id} not found")
            
            logger.info(f"✅ Found plant species: {plant_species.scientificName}")
            return self._build_species_response(plant_species)
            
        except Exception as e:
            logger.error(f"❌ Error fetching plant species {species_id}: {str(e)}")
            raise

    def update_plant_species(self, species_id: int, data: PlantSpeciesUpdate, tenant_id: UUID) -> PlantSpeciesResponse:
        try:
            logger.debug(f"🔄 Updating plant species {species_id} with data: {data.model_dump(exclude_unset=True)}")
            
            # Check if species exists
            existing_species = self.repository.get_plant_species_by_id(species_id, tenant_id)
            if not existing_species:
                raise TaxonomyNotFoundException(f"Plant species with ID {species_id} not found")
            
            # Validate genus exists if being updated
            if data.genusId is not None:
                if not self.repository.genus_exists(data.genusId, tenant_id):
                    raise TaxonomyValidationException(f"Genus with ID {data.genusId} not found")
            
            # Check for duplicate scientific name if being updated
            if data.scientificName:
                existing_with_name = self.repository.get_plant_species_by_scientific_name(data.scientificName, tenant_id)
                if existing_with_name and existing_with_name.id != species_id:
                    raise TaxonomyValidationException(f"Plant species with scientific name '{data.scientificName}' already exists")
            
            update_data = data.model_dump(exclude_unset=True)
            plant_species = self.repository.update_plant_species(species_id, update_data, tenant_id)
            
            logger.info(f"✅ Updated plant species: {plant_species.scientificName} (ID: {plant_species.id})")
            return self._build_species_response(plant_species)
            
        except IntegrityError as e:
            logger.error(f"❌ IntegrityError updating plant species: {str(e)}")
            raise TaxonomyValidationException(f"Plant species with scientific name '{data.scientificName}' already exists or invalid genus ID")
        except Exception as e:
            logger.error(f"❌ Error updating plant species {species_id}: {str(e)}")
            raise

    def delete_plant_species(self, species_id: int, tenant_id: UUID) -> Dict[str, Any]:
        try:
            logger.debug(f"🗑️ Deleting plant species ID: {species_id}")
            
            # Check if species exists
            existing_species = self.repository.get_plant_species_by_id(species_id, tenant_id)
            if not existing_species:
                raise TaxonomyNotFoundException(f"Plant species with ID {species_id} not found")
            
            # TODO: Check for related individual plants when that model is implemented
            # if self.repository.species_has_individual_plants(species_id, tenant_id):
            #     raise TaxonomyHasChildrenException("Cannot delete plant species that has individual plants")
            
            success = self.repository.delete_plant_species(species_id, tenant_id)
            if not success:
                raise TaxonomyNotFoundException(f"Plant species with ID {species_id} not found")
            
            logger.info(f"✅ Deleted plant species ID: {species_id}")
            return {"message": "Plant species deleted successfully"}
            
        except Exception as e:
            logger.error(f"❌ Error deleting plant species {species_id}: {str(e)}")
            raise

    def _build_species_response(self, plant_species) -> PlantSpeciesResponse:
        """Build PlantSpeciesResponse with proper relationships and counts"""
        
        # Get counts for related entities
        counts = self.repository.get_plant_species_counts(plant_species)
        
        # Convert to response format
        response_data = {
            "id": plant_species.id,
            "scientificName": plant_species.scientificName,
            "commonName": plant_species.commonName,
            "genusId": plant_species.genusId,
            "species": plant_species.species,
            "description": plant_species.description,
            "nativeRegion": plant_species.nativeRegion,
            "growthHabit": plant_species.growthHabit,
            "matureHeight": float(plant_species.matureHeight) if plant_species.matureHeight else None,
            "matureWidth": float(plant_species.matureWidth) if plant_species.matureWidth else None,
            "lifeCycleType": plant_species.lifeCycleType,
            "lightRequirements": plant_species.lightRequirements,
            "waterRequirements": plant_species.waterRequirements,
            "soilType": plant_species.soilType,
            "hardiness": plant_species.hardiness,
            "createdAt": plant_species.createdAt,
            "updatedAt": plant_species.updatedAt,
            "_count": PlantSpeciesCount(**counts)
        }
        
        # Add genus relationship with full taxonomy hierarchy if loaded
        if hasattr(plant_species, 'genus') and plant_species.genus:
            response_data["genus"] = self._build_genus_with_hierarchy(plant_species.genus)
        
        return PlantSpeciesResponse(**response_data)
    
    def _build_genus_with_hierarchy(self, genus):
        """Build genus response with full taxonomy hierarchy"""
        from app.schemas.taxonomy import (
            GenusResponse, FamilyResponse, OrderResponse, 
            ClassResponse, DivisionResponse, KingdomResponse
        )
        
        genus_data = {
            "id": genus.id,
            "name": genus.name,
            "commonName": genus.commonName,
            "description": genus.description,
            "familyId": genus.familyId,
            "createdAt": genus.createdAt,
            "updatedAt": genus.updatedAt
        }
        
        # Build family hierarchy if loaded
        if hasattr(genus, 'family') and genus.family:
            family = genus.family
            family_data = {
                "id": family.id,
                "name": family.name,
                "commonName": family.commonName,
                "description": family.description,
                "orderId": family.orderId,
                "createdAt": family.createdAt,
                "updatedAt": family.updatedAt
            }
            
            # Build order hierarchy if loaded
            if hasattr(family, 'order') and family.order:
                order = family.order
                order_data = {
                    "id": order.id,
                    "name": order.name,
                    "commonName": order.commonName,
                    "description": order.description,
                    "classId": order.classId,
                    "createdAt": order.createdAt,
                    "updatedAt": order.updatedAt
                }
                
                # Build class hierarchy if loaded
                if hasattr(order, 'class_') and order.class_:
                    class_ = order.class_
                    class_data = {
                        "id": class_.id,
                        "name": class_.name,
                        "commonName": class_.commonName,
                        "description": class_.description,
                        "divisionId": class_.divisionId,
                        "createdAt": class_.createdAt,
                        "updatedAt": class_.updatedAt
                    }
                    
                    # Build division hierarchy if loaded
                    if hasattr(class_, 'division') and class_.division:
                        division = class_.division
                        division_data = {
                            "id": division.id,
                            "name": division.name,
                            "commonName": division.commonName,
                            "description": division.description,
                            "kingdomId": division.kingdomId,
                            "createdAt": division.createdAt,
                            "updatedAt": division.updatedAt
                        }
                        
                        # Build kingdom if loaded
                        if hasattr(division, 'kingdom') and division.kingdom:
                            kingdom = division.kingdom
                            kingdom_data = {
                                "id": kingdom.id,
                                "name": kingdom.name,
                                "commonName": kingdom.commonName,
                                "description": kingdom.description,
                                "createdAt": kingdom.createdAt,
                                "updatedAt": kingdom.updatedAt
                            }
                            division_data["kingdom"] = KingdomResponse(**kingdom_data)
                        
                        class_data["division"] = DivisionResponse(**division_data)
                    
                    order_data["class"] = ClassResponse(**class_data)
                
                family_data["order"] = OrderResponse(**order_data)
            
            genus_data["family"] = FamilyResponse(**family_data)
        
        return GenusResponse(**genus_data)
