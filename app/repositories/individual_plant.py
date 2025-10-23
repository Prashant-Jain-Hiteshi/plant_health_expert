from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session, joinedload, selectinload
from sqlalchemy import and_, or_, func
from uuid import UUID

from app.models.individual_plant import IndividualPlant, HealthStatus
from app.models.plant_species import PlantSpecies
from app.models.genus import Genus
from app.models.family import Family
from app.models.order import Order
from app.models.taxonomy_class import Class
from app.models.division import Division
from app.models.kingdom import Kingdom


class IndividualPlantRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_individual_plant(self, data: dict, tenant_id: UUID) -> IndividualPlant:
        individual_plant = IndividualPlant(**data, tenant_id=str(tenant_id))
        self.db.add(individual_plant)
        self.db.commit()
        self.db.refresh(individual_plant)
        return individual_plant

    def get_all_individual_plants(
        self, 
        tenant_id: UUID, 
        skip: int = 0, 
        take: int = 50, 
        search: Optional[str] = None,
        species_id: Optional[int] = None,
        location_id: Optional[int] = None,
        health_status: Optional[str] = None
    ) -> tuple[List[IndividualPlant], int]:
        """Get paginated individual plants with advanced filtering"""
        
        # Base query with tenant filter
        query = self.db.query(IndividualPlant).filter(IndividualPlant.tenant_id == str(tenant_id))
        
        # Add search functionality (matches NestJS implementation)
        if search:
            search_filter = or_(
                IndividualPlant.plantTag.ilike(f"%{search}%"),
                IndividualPlant.plantName.ilike(f"%{search}%"),
                # Search in species scientific name
                IndividualPlant.species.has(PlantSpecies.scientificName.ilike(f"%{search}%")),
                # Search in species common name
                IndividualPlant.species.has(PlantSpecies.commonName.ilike(f"%{search}%"))
            )
            query = query.filter(search_filter)
        
        # Add filtering by species ID
        if species_id:
            query = query.filter(IndividualPlant.plantSpeciesId == species_id)
        
        # Add filtering by location ID
        if location_id:
            query = query.filter(IndividualPlant.locationId == location_id)
        
        # Add filtering by health status
        if health_status:
            try:
                health_status_enum = HealthStatus(health_status)
                query = query.filter(IndividualPlant.healthStatus == health_status_enum)
            except ValueError:
                # Invalid health status, return empty results
                return [], 0
        
        # Get total count for pagination
        total = query.count()
        
        # Apply pagination and ordering
        data = query.options(
            joinedload(IndividualPlant.species).joinedload(PlantSpecies.genus).joinedload(Genus.family).joinedload(Family.order).joinedload(Order.class_).joinedload(Class.division).joinedload(Division.kingdom)
        ).order_by(IndividualPlant.createdAt.desc()).offset(skip).limit(take).all()
        
        return data, total

    def get_individual_plant_by_id(self, plant_id: int, tenant_id: UUID) -> Optional[IndividualPlant]:
        return self.db.query(IndividualPlant).filter(
            and_(IndividualPlant.id == plant_id, IndividualPlant.tenant_id == str(tenant_id))
        ).options(
            joinedload(IndividualPlant.species).joinedload(PlantSpecies.genus).joinedload(Genus.family).joinedload(Family.order).joinedload(Order.class_).joinedload(Class.division).joinedload(Division.kingdom)
        ).first()

    def update_individual_plant(self, plant_id: int, data: dict, tenant_id: UUID) -> Optional[IndividualPlant]:
        individual_plant = self.db.query(IndividualPlant).filter(
            and_(IndividualPlant.id == plant_id, IndividualPlant.tenant_id == str(tenant_id))
        ).first()
        if individual_plant:
            for key, value in data.items():
                setattr(individual_plant, key, value)
            self.db.commit()
            self.db.refresh(individual_plant)
        return individual_plant

    def delete_individual_plant(self, plant_id: int, tenant_id: UUID) -> bool:
        individual_plant = self.db.query(IndividualPlant).filter(
            and_(IndividualPlant.id == plant_id, IndividualPlant.tenant_id == str(tenant_id))
        ).first()
        if individual_plant:
            self.db.delete(individual_plant)
            self.db.commit()
            return True
        return False

    def get_individual_plant_by_plant_tag(self, plant_tag: str, tenant_id: UUID) -> Optional[IndividualPlant]:
        """Check if plant tag already exists (for unique constraint validation)"""
        return self.db.query(IndividualPlant).filter(
            and_(
                IndividualPlant.plantTag == plant_tag,
                IndividualPlant.tenant_id == str(tenant_id)
            )
        ).first()

    def plant_species_exists(self, species_id: int, tenant_id: UUID) -> bool:
        """Validate that plant species exists before creating/updating individual plant"""
        return self.db.query(PlantSpecies).filter(
            and_(PlantSpecies.id == species_id, PlantSpecies.tenant_id == str(tenant_id))
        ).first() is not None

    def location_exists(self, location_id: int, tenant_id: UUID) -> bool:
        """Validate that location exists (placeholder implementation)"""
        # TODO: Implement when Location model is created
        # For now, assume location exists if ID is provided
        return True

    def get_individual_plant_counts(self, individual_plant: IndividualPlant) -> Dict[str, int]:
        """Get counts for related entities (placeholder implementation)"""
        # TODO: Implement actual counts when related models are created
        return {
            "healthAssessments": 0,
            "plantDiagnoses": 0, 
            "plantTreatments": 0,
            "images": 0
        }

    def get_plant_statistics(self, tenant_id: UUID) -> Dict[str, Any]:
        """Get plant statistics for the statistics endpoint"""
        try:
            # Count total species
            total_species = self.db.query(PlantSpecies).filter(
                PlantSpecies.tenant_id == str(tenant_id)
            ).count()
            
            # Count total individual plants
            total_individual_plants = self.db.query(IndividualPlant).filter(
                IndividualPlant.tenant_id == str(tenant_id)
            ).count()
            
            # Count plants by health status
            healthy_plants = self.db.query(IndividualPlant).filter(
                and_(
                    IndividualPlant.tenant_id == str(tenant_id),
                    IndividualPlant.healthStatus == HealthStatus.HEALTHY
                )
            ).count()
            
            diseased_plants = self.db.query(IndividualPlant).filter(
                and_(
                    IndividualPlant.tenant_id == str(tenant_id),
                    IndividualPlant.healthStatus == HealthStatus.DISEASED
                )
            ).count()
            
            critical_plants = self.db.query(IndividualPlant).filter(
                and_(
                    IndividualPlant.tenant_id == str(tenant_id),
                    IndividualPlant.healthStatus == HealthStatus.CRITICAL
                )
            ).count()
            
            stressed_plants = self.db.query(IndividualPlant).filter(
                and_(
                    IndividualPlant.tenant_id == str(tenant_id),
                    IndividualPlant.healthStatus == HealthStatus.STRESSED
                )
            ).count()
            
            dead_plants = self.db.query(IndividualPlant).filter(
                and_(
                    IndividualPlant.tenant_id == str(tenant_id),
                    IndividualPlant.healthStatus == HealthStatus.DEAD
                )
            ).count()
            
            recovering_plants = self.db.query(IndividualPlant).filter(
                and_(
                    IndividualPlant.tenant_id == str(tenant_id),
                    IndividualPlant.healthStatus == HealthStatus.RECOVERING
                )
            ).count()
            
            return {
                "totalSpecies": total_species,
                "totalIndividualPlants": total_individual_plants,
                "healthyPlants": healthy_plants,
                "diseasedPlants": diseased_plants,
                "criticalPlants": critical_plants,
                "healthDistribution": {
                    "HEALTHY": healthy_plants,
                    "STRESSED": stressed_plants,
                    "DISEASED": diseased_plants,
                    "CRITICAL": critical_plants,
                    "DEAD": dead_plants,
                    "RECOVERING": recovering_plants
                }
            }
        except Exception as e:
            # Return default statistics on error
            return {
                "totalSpecies": 0,
                "totalIndividualPlants": 0,
                "healthyPlants": 0,
                "diseasedPlants": 0,
                "criticalPlants": 0,
                "healthDistribution": {
                    "HEALTHY": 0,
                    "STRESSED": 0,
                    "DISEASED": 0,
                    "CRITICAL": 0,
                    "DEAD": 0,
                    "RECOVERING": 0
                }
            }
