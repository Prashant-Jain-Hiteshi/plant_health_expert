from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session, joinedload, selectinload
from sqlalchemy import and_, or_, func
from uuid import UUID

from app.models.continent import Continent
from app.models.country import Country
from app.models.state_province import StateProvince
from app.models.district import District
from app.models.city import City


class GeographicRepository:
    def __init__(self, db: Session):
        self.db = db

    # ==================== CONTINENT METHODS ====================

    def create_continent(self, data: dict, tenant_id: UUID) -> Continent:
        continent = Continent(**data, tenant_id=str(tenant_id))
        self.db.add(continent)
        self.db.commit()
        self.db.refresh(continent)
        return continent

    def get_all_continents(self, tenant_id: UUID) -> List[Continent]:
        return self.db.query(Continent).filter(
            Continent.tenant_id == str(tenant_id)
        ).options(
            selectinload(Continent.countries)
        ).order_by(Continent.name.asc()).all()

    def get_continent_by_id(self, continent_id: int, tenant_id: UUID) -> Optional[Continent]:
        return self.db.query(Continent).filter(
            and_(Continent.id == continent_id, Continent.tenant_id == str(tenant_id))
        ).options(
            selectinload(Continent.countries)
        ).first()

    def update_continent(self, continent_id: int, data: dict, tenant_id: UUID) -> Optional[Continent]:
        continent = self.db.query(Continent).filter(
            and_(Continent.id == continent_id, Continent.tenant_id == str(tenant_id))
        ).first()
        if continent:
            for key, value in data.items():
                setattr(continent, key, value)
            self.db.commit()
            self.db.refresh(continent)
        return continent

    def delete_continent(self, continent_id: int, tenant_id: UUID) -> bool:
        continent = self.db.query(Continent).filter(
            and_(Continent.id == continent_id, Continent.tenant_id == str(tenant_id))
        ).first()
        if continent:
            self.db.delete(continent)
            self.db.commit()
            return True
        return False

    def get_continent_by_name(self, name: str, tenant_id: UUID) -> Optional[Continent]:
        return self.db.query(Continent).filter(
            and_(
                Continent.name.ilike(name),
                Continent.tenant_id == str(tenant_id)
            )
        ).first()

    # ==================== COUNTRY METHODS ====================

    def create_country(self, data: dict, tenant_id: UUID) -> Country:
        country = Country(**data, tenant_id=str(tenant_id))
        self.db.add(country)
        self.db.commit()
        self.db.refresh(country)
        return country

    def get_countries_by_continent(self, continent_id: int, tenant_id: UUID) -> List[Country]:
        return self.db.query(Country).filter(
            and_(
                Country.continentId == continent_id,
                Country.tenant_id == str(tenant_id)
            )
        ).order_by(Country.name.asc()).all()

    def get_all_countries(
        self, 
        tenant_id: UUID, 
        skip: int = 0, 
        take: int = 50, 
        search: Optional[str] = None
    ) -> tuple[List[Country], int]:
        query = self.db.query(Country).filter(Country.tenant_id == str(tenant_id))
        
        if search:
            query = query.filter(Country.name.ilike(f"%{search}%"))
        
        total = query.count()
        
        data = query.options(
            joinedload(Country.continent)
        ).order_by(Country.name.asc()).offset(skip).limit(take).all()
        
        return data, total

    def get_country_by_id(self, country_id: int, tenant_id: UUID) -> Optional[Country]:
        return self.db.query(Country).filter(
            and_(Country.id == country_id, Country.tenant_id == str(tenant_id))
        ).options(
            joinedload(Country.continent),
            selectinload(Country.stateProvinces)
        ).first()

    def update_country(self, country_id: int, data: dict, tenant_id: UUID) -> Optional[Country]:
        country = self.db.query(Country).filter(
            and_(Country.id == country_id, Country.tenant_id == str(tenant_id))
        ).first()
        if country:
            for key, value in data.items():
                setattr(country, key, value)
            self.db.commit()
            self.db.refresh(country)
        return country

    def delete_country(self, country_id: int, tenant_id: UUID) -> bool:
        country = self.db.query(Country).filter(
            and_(Country.id == country_id, Country.tenant_id == str(tenant_id))
        ).first()
        if country:
            self.db.delete(country)
            self.db.commit()
            return True
        return False

    def continent_exists(self, continent_id: int, tenant_id: UUID) -> bool:
        return self.db.query(Continent).filter(
            and_(Continent.id == continent_id, Continent.tenant_id == str(tenant_id))
        ).first() is not None

    # ==================== STATE/PROVINCE METHODS ====================

    def create_state(self, data: dict, tenant_id: UUID) -> StateProvince:
        state = StateProvince(**data, tenant_id=str(tenant_id))
        self.db.add(state)
        self.db.commit()
        self.db.refresh(state)
        return state

    def get_states_by_country(self, country_id: int, tenant_id: UUID) -> List[StateProvince]:
        return self.db.query(StateProvince).filter(
            and_(
                StateProvince.countryId == country_id,
                StateProvince.tenant_id == str(tenant_id)
            )
        ).order_by(StateProvince.name.asc()).all()

    def get_all_states(
        self, 
        tenant_id: UUID, 
        skip: int = 0, 
        take: int = 50, 
        search: Optional[str] = None
    ) -> tuple[List[StateProvince], int]:
        query = self.db.query(StateProvince).filter(StateProvince.tenant_id == str(tenant_id))
        
        if search:
            query = query.filter(StateProvince.name.ilike(f"%{search}%"))
        
        total = query.count()
        
        data = query.options(
            joinedload(StateProvince.country).joinedload(Country.continent)
        ).order_by(StateProvince.name.asc()).offset(skip).limit(take).all()
        
        return data, total

    def get_state_by_id(self, state_id: int, tenant_id: UUID) -> Optional[StateProvince]:
        return self.db.query(StateProvince).filter(
            and_(StateProvince.id == state_id, StateProvince.tenant_id == str(tenant_id))
        ).options(
            joinedload(StateProvince.country).joinedload(Country.continent),
            selectinload(StateProvince.districts)
        ).first()

    def update_state(self, state_id: int, data: dict, tenant_id: UUID) -> Optional[StateProvince]:
        state = self.db.query(StateProvince).filter(
            and_(StateProvince.id == state_id, StateProvince.tenant_id == str(tenant_id))
        ).first()
        if state:
            for key, value in data.items():
                setattr(state, key, value)
            self.db.commit()
            self.db.refresh(state)
        return state

    def delete_state(self, state_id: int, tenant_id: UUID) -> bool:
        state = self.db.query(StateProvince).filter(
            and_(StateProvince.id == state_id, StateProvince.tenant_id == str(tenant_id))
        ).first()
        if state:
            self.db.delete(state)
            self.db.commit()
            return True
        return False

    def country_exists(self, country_id: int, tenant_id: UUID) -> bool:
        return self.db.query(Country).filter(
            and_(Country.id == country_id, Country.tenant_id == str(tenant_id))
        ).first() is not None

    # ==================== DISTRICT METHODS ====================

    def create_district(self, data: dict, tenant_id: UUID) -> District:
        district = District(**data, tenant_id=str(tenant_id))
        self.db.add(district)
        self.db.commit()
        self.db.refresh(district)
        return district

    def get_districts_by_state(self, state_id: int, tenant_id: UUID) -> List[District]:
        return self.db.query(District).filter(
            and_(
                District.stateProvinceId == state_id,
                District.tenant_id == str(tenant_id)
            )
        ).order_by(District.name.asc()).all()

    def get_all_districts(
        self, 
        tenant_id: UUID, 
        skip: int = 0, 
        take: int = 50, 
        search: Optional[str] = None
    ) -> tuple[List[District], int]:
        query = self.db.query(District).filter(District.tenant_id == str(tenant_id))
        
        if search:
            query = query.filter(District.name.ilike(f"%{search}%"))
        
        total = query.count()
        
        data = query.options(
            joinedload(District.stateProvince).joinedload(StateProvince.country).joinedload(Country.continent)
        ).order_by(District.name.asc()).offset(skip).limit(take).all()
        
        return data, total

    def get_district_by_id(self, district_id: int, tenant_id: UUID) -> Optional[District]:
        return self.db.query(District).filter(
            and_(District.id == district_id, District.tenant_id == str(tenant_id))
        ).options(
            joinedload(District.stateProvince).joinedload(StateProvince.country).joinedload(Country.continent),
            selectinload(District.cities)
        ).first()

    def update_district(self, district_id: int, data: dict, tenant_id: UUID) -> Optional[District]:
        district = self.db.query(District).filter(
            and_(District.id == district_id, District.tenant_id == str(tenant_id))
        ).first()
        if district:
            for key, value in data.items():
                setattr(district, key, value)
            self.db.commit()
            self.db.refresh(district)
        return district

    def delete_district(self, district_id: int, tenant_id: UUID) -> bool:
        district = self.db.query(District).filter(
            and_(District.id == district_id, District.tenant_id == str(tenant_id))
        ).first()
        if district:
            self.db.delete(district)
            self.db.commit()
            return True
        return False

    def state_exists(self, state_id: int, tenant_id: UUID) -> bool:
        return self.db.query(StateProvince).filter(
            and_(StateProvince.id == state_id, StateProvince.tenant_id == str(tenant_id))
        ).first() is not None

    # ==================== CITY METHODS ====================

    def create_city(self, data: dict, tenant_id: UUID) -> City:
        city = City(**data, tenant_id=str(tenant_id))
        self.db.add(city)
        self.db.commit()
        self.db.refresh(city)
        return city

    def get_cities_by_district(self, district_id: int, tenant_id: UUID) -> List[City]:
        return self.db.query(City).filter(
            and_(
                City.districtId == district_id,
                City.tenant_id == str(tenant_id)
            )
        ).order_by(City.name.asc()).all()

    def get_all_cities(
        self, 
        tenant_id: UUID, 
        skip: int = 0, 
        take: int = 50, 
        search: Optional[str] = None
    ) -> tuple[List[City], int]:
        query = self.db.query(City).filter(City.tenant_id == str(tenant_id))
        
        if search:
            query = query.filter(City.name.ilike(f"%{search}%"))
        
        total = query.count()
        
        data = query.options(
            joinedload(City.district).joinedload(District.stateProvince).joinedload(StateProvince.country).joinedload(Country.continent)
        ).order_by(City.name.asc()).offset(skip).limit(take).all()
        
        return data, total

    def get_city_by_id(self, city_id: int, tenant_id: UUID) -> Optional[City]:
        return self.db.query(City).filter(
            and_(City.id == city_id, City.tenant_id == str(tenant_id))
        ).options(
            joinedload(City.district).joinedload(District.stateProvince).joinedload(StateProvince.country).joinedload(Country.continent),
            selectinload(City.locations)
        ).first()

    def update_city(self, city_id: int, data: dict, tenant_id: UUID) -> Optional[City]:
        city = self.db.query(City).filter(
            and_(City.id == city_id, City.tenant_id == str(tenant_id))
        ).first()
        if city:
            for key, value in data.items():
                setattr(city, key, value)
            self.db.commit()
            self.db.refresh(city)
        return city

    def delete_city(self, city_id: int, tenant_id: UUID) -> bool:
        city = self.db.query(City).filter(
            and_(City.id == city_id, City.tenant_id == str(tenant_id))
        ).first()
        if city:
            self.db.delete(city)
            self.db.commit()
            return True
        return False

    def district_exists(self, district_id: int, tenant_id: UUID) -> bool:
        return self.db.query(District).filter(
            and_(District.id == district_id, District.tenant_id == str(tenant_id))
        ).first() is not None

    # ==================== HIERARCHY NAVIGATION ====================

    def get_hierarchy_path(self, city_id: int, tenant_id: UUID) -> Optional[Dict[str, Any]]:
        city = self.db.query(City).filter(
            and_(City.id == city_id, City.tenant_id == str(tenant_id))
        ).options(
            joinedload(City.district).joinedload(District.stateProvince).joinedload(StateProvince.country).joinedload(Country.continent)
        ).first()
        
        if not city:
            return None
            
        return {
            "continent": city.district.stateProvince.country.continent,
            "country": city.district.stateProvince.country,
            "state": city.district.stateProvince,
            "district": city.district,
            "city": city
        }

    def get_geographic_counts(self, entity, tenant_id: UUID) -> Dict[str, int]:
        """Get counts for related entities"""
        if isinstance(entity, Continent):
            return {
                "countries": self.db.query(Country).filter(
                    and_(Country.continentId == entity.id, Country.tenant_id == str(tenant_id))
                ).count()
            }
        elif isinstance(entity, Country):
            return {
                "stateProvinces": self.db.query(StateProvince).filter(
                    and_(StateProvince.countryId == entity.id, StateProvince.tenant_id == str(tenant_id))
                ).count()
            }
        elif isinstance(entity, StateProvince):
            return {
                "districts": self.db.query(District).filter(
                    and_(District.stateProvinceId == entity.id, District.tenant_id == str(tenant_id))
                ).count()
            }
        elif isinstance(entity, District):
            return {
                "cities": self.db.query(City).filter(
                    and_(City.districtId == entity.id, City.tenant_id == str(tenant_id))
                ).count()
            }
        elif isinstance(entity, City):
            from app.models.location import Location
            return {
                "locations": self.db.query(Location).filter(
                    and_(Location.cityId == entity.id, Location.tenant_id == str(tenant_id))
                ).count()
            }
        return {}
