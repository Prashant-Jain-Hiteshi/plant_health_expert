from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session, joinedload, selectinload
from sqlalchemy import and_, or_, func
from uuid import UUID

from app.models.location import Location
from app.models.city import City
from app.models.district import District
from app.models.state_province import StateProvince
from app.models.country import Country
from app.models.continent import Continent


class LocationRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_location(self, data: dict, tenant_id: UUID) -> Location:
        location = Location(**data, tenant_id=str(tenant_id))
        self.db.add(location)
        self.db.commit()
        self.db.refresh(location)
        return location

    def get_all_locations(
        self, 
        tenant_id: UUID, 
        skip: int = 0, 
        take: int = 50, 
        search: Optional[str] = None
    ) -> tuple[List[Location], int]:
        query = self.db.query(Location).filter(Location.tenant_id == str(tenant_id))
        
        if search:
            query = query.filter(Location.name.ilike(f"%{search}%"))
        
        total = query.count()
        
        data = query.options(
            joinedload(Location.city).joinedload(City.district).joinedload(District.stateProvince).joinedload(StateProvince.country).joinedload(Country.continent)
        ).order_by(Location.name.asc()).offset(skip).limit(take).all()
        
        return data, total

    def get_location_by_id(self, location_id: int, tenant_id: UUID) -> Optional[Location]:
        return self.db.query(Location).filter(
            and_(Location.id == location_id, Location.tenant_id == str(tenant_id))
        ).options(
            joinedload(Location.city).joinedload(City.district).joinedload(District.stateProvince).joinedload(StateProvince.country).joinedload(Country.continent),
            selectinload(Location.individual_plants)
        ).first()

    def update_location(self, location_id: int, data: dict, tenant_id: UUID) -> Optional[Location]:
        location = self.db.query(Location).filter(
            and_(Location.id == location_id, Location.tenant_id == str(tenant_id))
        ).first()
        if location:
            for key, value in data.items():
                setattr(location, key, value)
            self.db.commit()
            self.db.refresh(location)
        return location

    def delete_location(self, location_id: int, tenant_id: UUID) -> bool:
        location = self.db.query(Location).filter(
            and_(Location.id == location_id, Location.tenant_id == str(tenant_id))
        ).first()
        if location:
            self.db.delete(location)
            self.db.commit()
            return True
        return False

    def get_location_by_name_and_city(self, name: str, city_id: Optional[int], tenant_id: UUID) -> Optional[Location]:
        """Check for duplicate location name within the same city or globally"""
        where_conditions = [
            Location.name.ilike(name),
            Location.tenant_id == str(tenant_id)
        ]
        
        if city_id:
            where_conditions.append(Location.cityId == city_id)
        else:
            where_conditions.append(Location.cityId.is_(None))
            
        return self.db.query(Location).filter(and_(*where_conditions)).first()

    def city_exists(self, city_id: int, tenant_id: UUID) -> bool:
        """Validate that city exists"""
        return self.db.query(City).filter(
            and_(City.id == city_id, City.tenant_id == str(tenant_id))
        ).first() is not None

    def find_by_geography(self, filters: Dict[str, Any], tenant_id: UUID) -> tuple[List[Location], int]:
        """Find locations by geographic filters"""
        skip = filters.get('skip', 0)
        take = filters.get('take', 50)
        search = filters.get('search')
        
        query = self.db.query(Location).filter(Location.tenant_id == str(tenant_id))
        
        # Add search functionality
        if search:
            query = query.filter(Location.name.ilike(f"%{search}%"))
        
        # Add geographic filtering
        if filters.get('cityId'):
            query = query.filter(Location.cityId == filters['cityId'])
        elif filters.get('districtId'):
            query = query.join(City).filter(City.districtId == filters['districtId'])
        elif filters.get('stateId'):
            query = query.join(City).filter(City.stateProvinceId == filters['stateId'])
        elif filters.get('countryId'):
            query = query.join(City).filter(City.countryId == filters['countryId'])
        elif filters.get('continentId'):
            query = query.join(City).join(Country).filter(Country.continentId == filters['continentId'])
        
        total = query.count()
        
        data = query.options(
            joinedload(Location.city).joinedload(City.district).joinedload(District.stateProvince).joinedload(StateProvince.country).joinedload(Country.continent)
        ).order_by(Location.name.asc()).offset(skip).limit(take).all()
        
        return data, total

    def find_with_hierarchy(self, location_id: int, tenant_id: UUID) -> Optional[Location]:
        """Find location with full geographic hierarchy"""
        return self.db.query(Location).filter(
            and_(Location.id == location_id, Location.tenant_id == str(tenant_id))
        ).options(
            joinedload(Location.city).joinedload(City.district).joinedload(District.stateProvince).joinedload(StateProvince.country).joinedload(Country.continent),
            selectinload(Location.individual_plants)
        ).first()

    def find_by_city(self, city_id: int, tenant_id: UUID, skip: int = 0, take: int = 50) -> tuple[List[Location], int]:
        """Find locations by city"""
        query = self.db.query(Location).filter(
            and_(
                Location.cityId == city_id,
                Location.tenant_id == str(tenant_id)
            )
        )
        
        total = query.count()
        
        data = query.options(
            joinedload(Location.city).joinedload(City.district).joinedload(District.stateProvince).joinedload(StateProvince.country).joinedload(Country.continent)
        ).order_by(Location.name.asc()).offset(skip).limit(take).all()
        
        return data, total

    def get_location_statistics(self, tenant_id: UUID) -> Dict[str, Any]:
        """Get location statistics"""
        try:
            # Total locations
            total_locations = self.db.query(Location).filter(
                Location.tenant_id == str(tenant_id)
            ).count()
            
            # Locations with geography (have cityId)
            locations_with_geography = self.db.query(Location).filter(
                and_(
                    Location.tenant_id == str(tenant_id),
                    Location.cityId.isnot(None)
                )
            ).count()
            
            # Locations without geography
            locations_without_geography = total_locations - locations_with_geography
            
            # Locations by city
            locations_by_city = self.db.query(
                Location.cityId,
                func.count(Location.id).label('count')
            ).filter(
                and_(
                    Location.tenant_id == str(tenant_id),
                    Location.cityId.isnot(None)
                )
            ).group_by(Location.cityId).all()
            
            locations_by_city_list = [
                {"cityId": city_id, "count": count} 
                for city_id, count in locations_by_city
            ]
            
            return {
                "totalLocations": total_locations,
                "locationsWithGeography": locations_with_geography,
                "locationsWithoutGeography": locations_without_geography,
                "locationsByCity": locations_by_city_list
            }
        except Exception as e:
            return {
                "totalLocations": 0,
                "locationsWithGeography": 0,
                "locationsWithoutGeography": 0,
                "locationsByCity": []
            }

    def get_location_counts(self, location: Location) -> Dict[str, int]:
        """Get counts for related entities (placeholder implementation)"""
        # TODO: Implement actual counts when related models are created
        return {
            "plants": len(location.individual_plants) if hasattr(location, 'individual_plants') and location.individual_plants else 0,
            "environmentalMeasurements": 0,
            "weatherEvents": 0,
            "pollutionIncidents": 0
        }
