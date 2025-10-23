from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session, joinedload, selectinload
from sqlalchemy import and_, or_, func
from uuid import UUID

from app.models.plant_species import PlantSpecies
from app.models.genus import Genus
from app.models.family import Family
from app.models.order import Order
from app.models.taxonomy_class import Class
from app.models.division import Division
from app.models.kingdom import Kingdom


class PlantSpeciesRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_plant_species(self, data: dict, tenant_id: UUID) -> PlantSpecies:
        plant_species = PlantSpecies(**data, tenant_id=str(tenant_id))
        self.db.add(plant_species)
        self.db.commit()
        self.db.refresh(plant_species)
        return plant_species

    def get_all_plant_species(
        self, 
        tenant_id: UUID, 
        skip: int = 0, 
        take: int = 50, 
        search: Optional[str] = None
    ) -> tuple[List[PlantSpecies], int]:
        """Get paginated plant species with search functionality"""
        
        # Base query with tenant filter
        query = self.db.query(PlantSpecies).filter(PlantSpecies.tenant_id == str(tenant_id))
        
        # Add search functionality (matches NestJS implementation)
        if search:
            search_filter = or_(
                PlantSpecies.scientificName.ilike(f"%{search}%"),
                PlantSpecies.commonName.ilike(f"%{search}%"),
                # Search in genus name
                PlantSpecies.genus.has(Genus.name.ilike(f"%{search}%")),
                # Search in family name (through genus)
                PlantSpecies.genus.has(
                    Genus.family.has(Family.name.ilike(f"%{search}%"))
                )
            )
            query = query.filter(search_filter)
        
        # Get total count for pagination
        total = query.count()
        
        # Apply pagination and ordering
        data = query.options(
            joinedload(PlantSpecies.genus).joinedload(Genus.family).joinedload(Family.order).joinedload(Order.class_).joinedload(Class.division).joinedload(Division.kingdom)
        ).order_by(PlantSpecies.scientificName.asc()).offset(skip).limit(take).all()
        
        return data, total

    def get_plant_species_by_id(self, species_id: int, tenant_id: UUID) -> Optional[PlantSpecies]:
        return self.db.query(PlantSpecies).filter(
            and_(PlantSpecies.id == species_id, PlantSpecies.tenant_id == str(tenant_id))
        ).options(
            joinedload(PlantSpecies.genus).joinedload(Genus.family).joinedload(Family.order).joinedload(Order.class_).joinedload(Class.division).joinedload(Division.kingdom)
        ).first()

    def update_plant_species(self, species_id: int, data: dict, tenant_id: UUID) -> Optional[PlantSpecies]:
        plant_species = self.db.query(PlantSpecies).filter(
            and_(PlantSpecies.id == species_id, PlantSpecies.tenant_id == str(tenant_id))
        ).first()
        if plant_species:
            for key, value in data.items():
                setattr(plant_species, key, value)
            self.db.commit()
            self.db.refresh(plant_species)
        return plant_species

    def delete_plant_species(self, species_id: int, tenant_id: UUID) -> bool:
        plant_species = self.db.query(PlantSpecies).filter(
            and_(PlantSpecies.id == species_id, PlantSpecies.tenant_id == str(tenant_id))
        ).first()
        if plant_species:
            self.db.delete(plant_species)
            self.db.commit()
            return True
        return False

    def get_plant_species_by_scientific_name(self, scientific_name: str, tenant_id: UUID) -> Optional[PlantSpecies]:
        """Check if scientific name already exists (for unique constraint validation)"""
        return self.db.query(PlantSpecies).filter(
            and_(
                PlantSpecies.scientificName == scientific_name,
                PlantSpecies.tenant_id == str(tenant_id)
            )
        ).first()

    def genus_exists(self, genus_id: int, tenant_id: UUID) -> bool:
        """Validate that genus exists before creating/updating plant species"""
        return self.db.query(Genus).filter(
            and_(Genus.id == genus_id, Genus.tenant_id == tenant_id)
        ).first() is not None

    def get_plant_species_counts(self, plant_species: PlantSpecies) -> Dict[str, int]:
        """Get counts for related entities (placeholder implementation)"""
        # TODO: Implement actual counts when related models are created
        return {
            "individualPlants": 0,
            "environmentalRequirements": 0, 
            "diseaseSusceptibilities": 0,
            "images": 0
        }
