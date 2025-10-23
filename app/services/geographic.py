import logging
from typing import List, Dict, Any, Optional
from uuid import UUID
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.repositories.geographic import GeographicRepository
from app.schemas.geographic import (
    CreateContinentDto, UpdateContinentDto, ContinentResponse, ContinentCount,
    CreateCountryDto, UpdateCountryDto, CountryResponse, CountryCount, CountryPaginatedResponse,
    CreateStateDto, UpdateStateDto, StateProvinceResponse, StateProvinceCount, StateProvincePaginatedResponse,
    CreateDistrictDto, UpdateDistrictDto, DistrictResponse, DistrictCount, DistrictPaginatedResponse,
    CreateCityDto, UpdateCityDto, CityResponse, CityCount, CityPaginatedResponse,
    HierarchyPathResponse
)
from app.utils.exceptions import (
    TaxonomyNotFoundException,
    TaxonomyValidationException
)

logger = logging.getLogger(__name__)


class GeographicService:
    def __init__(self, db: Session):
        self.db = db
        self.repository = GeographicRepository(db)

    # ==================== CONTINENT METHODS ====================

    def create_continent(self, data: CreateContinentDto, tenant_id: UUID) -> ContinentResponse:
        try:
            logger.debug(f"🌍 Creating continent with data: {data.model_dump()}")
            
            # Check for duplicate continent name
            existing_continent = self.repository.get_continent_by_name(data.name, tenant_id)
            if existing_continent:
                raise TaxonomyValidationException(f"Continent with name '{data.name}' already exists")
            
            continent_data = data.model_dump()
            continent = self.repository.create_continent(continent_data, tenant_id)
            
            logger.info(f"✅ Created continent: {continent.name} (ID: {continent.id})")
            return self._build_continent_response(continent, include_children=False)
            
        except IntegrityError as e:
            logger.error(f"❌ IntegrityError creating continent: {str(e)}")
            raise TaxonomyValidationException(f"Continent with name '{data.name}' already exists")
        except Exception as e:
            logger.error(f"❌ Error creating continent: {str(e)}")
            raise

    def find_all_continents(self, tenant_id: UUID) -> List[ContinentResponse]:
        try:
            continents = self.repository.get_all_continents(tenant_id)
            return [self._build_continent_response(continent, include_children=False) for continent in continents]
        except Exception as e:
            logger.error(f"❌ Error fetching continents: {str(e)}")
            raise

    def find_one_continent(self, continent_id: int, tenant_id: UUID) -> ContinentResponse:
        try:
            continent = self.repository.get_continent_by_id(continent_id, tenant_id)
            if not continent:
                raise TaxonomyNotFoundException(f"Continent with ID {continent_id} not found")
            return self._build_continent_response(continent, include_children=False)
        except Exception as e:
            logger.error(f"❌ Error fetching continent {continent_id}: {str(e)}")
            raise

    def update_continent(self, continent_id: int, data: UpdateContinentDto, tenant_id: UUID) -> ContinentResponse:
        try:
            existing_continent = self.repository.get_continent_by_id(continent_id, tenant_id)
            if not existing_continent:
                raise TaxonomyNotFoundException(f"Continent with ID {continent_id} not found")
            
            update_data = data.model_dump(exclude_unset=True)
            continent = self.repository.update_continent(continent_id, update_data, tenant_id)
            
            logger.info(f"✅ Updated continent: {continent.name} (ID: {continent.id})")
            return self._build_continent_response(continent, include_children=False)
        except Exception as e:
            logger.error(f"❌ Error updating continent {continent_id}: {str(e)}")
            raise

    def remove_continent(self, continent_id: int, tenant_id: UUID) -> Dict[str, Any]:
        try:
            existing_continent = self.repository.get_continent_by_id(continent_id, tenant_id)
            if not existing_continent:
                raise TaxonomyNotFoundException(f"Continent with ID {continent_id} not found")
            
            success = self.repository.delete_continent(continent_id, tenant_id)
            if not success:
                raise TaxonomyNotFoundException(f"Continent with ID {continent_id} not found")
            
            logger.info(f"✅ Deleted continent ID: {continent_id}")
            return {"message": "Continent deleted successfully"}
        except Exception as e:
            logger.error(f"❌ Error deleting continent {continent_id}: {str(e)}")
            raise

    # ==================== COUNTRY METHODS ====================

    def create_country(self, data: CreateCountryDto, tenant_id: UUID) -> CountryResponse:
        try:
            logger.debug(f"🏳️ Creating country with data: {data.model_dump()}")
            
            # Validate continent exists
            if not self.repository.continent_exists(data.continentId, tenant_id):
                raise TaxonomyValidationException(f"Continent with ID {data.continentId} not found")
            
            country_data = data.model_dump()
            country = self.repository.create_country(country_data, tenant_id)
            
            logger.info(f"✅ Created country: {country.name} (ID: {country.id})")
            return self._build_country_response(country, include_children=False, include_parent=True)
            
        except IntegrityError as e:
            logger.error(f"❌ IntegrityError creating country: {str(e)}")
            raise TaxonomyValidationException(f"Country with name '{data.name}' already exists in this continent")
        except Exception as e:
            logger.error(f"❌ Error creating country: {str(e)}")
            raise

    def find_countries_by_continent(self, continent_id: int, tenant_id: UUID) -> List[CountryResponse]:
        try:
            countries = self.repository.get_countries_by_continent(continent_id, tenant_id)
            return [self._build_country_response(country, include_children=False, include_parent=True) for country in countries]
        except Exception as e:
            logger.error(f"❌ Error fetching countries for continent {continent_id}: {str(e)}")
            raise

    def find_all_countries(
        self, 
        tenant_id: UUID, 
        skip: int = 0, 
        take: int = 50, 
        search: Optional[str] = None
    ) -> CountryPaginatedResponse:
        try:
            data, total = self.repository.get_all_countries(tenant_id, skip, take, search)
            
            country_responses = [self._build_country_response(country, include_children=False, include_parent=True) for country in data]
            
            page = (skip // take) + 1 if take > 0 else 1
            total_pages = (total + take - 1) // take if take > 0 else 1
            
            return CountryPaginatedResponse(
                data=country_responses,
                total=total,
                page=page,
                pageSize=take,
                totalPages=total_pages
            )
        except Exception as e:
            logger.error(f"❌ Error fetching countries: {str(e)}")
            raise

    def find_one_country(self, country_id: int, tenant_id: UUID) -> CountryResponse:
        try:
            country = self.repository.get_country_by_id(country_id, tenant_id)
            if not country:
                raise TaxonomyNotFoundException(f"Country with ID {country_id} not found")
            return self._build_country_response(country, include_children=False, include_parent=True)
        except Exception as e:
            logger.error(f"❌ Error fetching country {country_id}: {str(e)}")
            raise

    def update_country(self, country_id: int, data: UpdateCountryDto, tenant_id: UUID) -> CountryResponse:
        try:
            existing_country = self.repository.get_country_by_id(country_id, tenant_id)
            if not existing_country:
                raise TaxonomyNotFoundException(f"Country with ID {country_id} not found")
            
            update_data = data.model_dump(exclude_unset=True)
            country = self.repository.update_country(country_id, update_data, tenant_id)
            
            logger.info(f"✅ Updated country: {country.name} (ID: {country.id})")
            return self._build_country_response(country, include_children=False, include_parent=True)
        except Exception as e:
            logger.error(f"❌ Error updating country {country_id}: {str(e)}")
            raise

    def remove_country(self, country_id: int, tenant_id: UUID) -> Dict[str, Any]:
        try:
            existing_country = self.repository.get_country_by_id(country_id, tenant_id)
            if not existing_country:
                raise TaxonomyNotFoundException(f"Country with ID {country_id} not found")
            
            success = self.repository.delete_country(country_id, tenant_id)
            if not success:
                raise TaxonomyNotFoundException(f"Country with ID {country_id} not found")
            
            logger.info(f"✅ Deleted country ID: {country_id}")
            return {"message": "Country deleted successfully"}
        except Exception as e:
            logger.error(f"❌ Error deleting country {country_id}: {str(e)}")
            raise

    # ==================== STATE/PROVINCE METHODS ====================

    def create_state(self, data: CreateStateDto, tenant_id: UUID) -> StateProvinceResponse:
        try:
            logger.debug(f"🏛️ Creating state with data: {data.model_dump()}")
            
            # Validate country exists
            if not self.repository.country_exists(data.countryId, tenant_id):
                raise TaxonomyValidationException(f"Country with ID {data.countryId} not found")
            
            state_data = data.model_dump()
            state = self.repository.create_state(state_data, tenant_id)
            
            logger.info(f"✅ Created state: {state.name} (ID: {state.id})")
            return self._build_state_response(state, include_children=False, include_parent=True)
            
        except IntegrityError as e:
            logger.error(f"❌ IntegrityError creating state: {str(e)}")
            raise TaxonomyValidationException(f"State with name '{data.name}' already exists in this country")
        except Exception as e:
            logger.error(f"❌ Error creating state: {str(e)}")
            raise

    def find_states_by_country(self, country_id: int, tenant_id: UUID) -> List[StateProvinceResponse]:
        try:
            states = self.repository.get_states_by_country(country_id, tenant_id)
            return [self._build_state_response(state, include_children=False, include_parent=True) for state in states]
        except Exception as e:
            logger.error(f"❌ Error fetching states for country {country_id}: {str(e)}")
            raise

    def find_all_states(
        self, 
        tenant_id: UUID, 
        skip: int = 0, 
        take: int = 50, 
        search: Optional[str] = None
    ) -> StateProvincePaginatedResponse:
        try:
            data, total = self.repository.get_all_states(tenant_id, skip, take, search)
            
            state_responses = [self._build_state_response(state, include_children=False, include_parent=True) for state in data]
            
            page = (skip // take) + 1 if take > 0 else 1
            total_pages = (total + take - 1) // take if take > 0 else 1
            
            return StateProvincePaginatedResponse(
                data=state_responses,
                total=total,
                page=page,
                pageSize=take,
                totalPages=total_pages
            )
        except Exception as e:
            logger.error(f"❌ Error fetching states: {str(e)}")
            raise

    def find_one_state(self, state_id: int, tenant_id: UUID) -> StateProvinceResponse:
        try:
            state = self.repository.get_state_by_id(state_id, tenant_id)
            if not state:
                raise TaxonomyNotFoundException(f"State with ID {state_id} not found")
            return self._build_state_response(state, include_children=False, include_parent=True)
        except Exception as e:
            logger.error(f"❌ Error fetching state {state_id}: {str(e)}")
            raise

    def update_state(self, state_id: int, data: UpdateStateDto, tenant_id: UUID) -> StateProvinceResponse:
        try:
            existing_state = self.repository.get_state_by_id(state_id, tenant_id)
            if not existing_state:
                raise TaxonomyNotFoundException(f"State with ID {state_id} not found")
            
            update_data = data.model_dump(exclude_unset=True)
            state = self.repository.update_state(state_id, update_data, tenant_id)
            
            logger.info(f"✅ Updated state: {state.name} (ID: {state.id})")
            return self._build_state_response(state, include_children=False, include_parent=True)
        except Exception as e:
            logger.error(f"❌ Error updating state {state_id}: {str(e)}")
            raise

    def remove_state(self, state_id: int, tenant_id: UUID) -> Dict[str, Any]:
        try:
            existing_state = self.repository.get_state_by_id(state_id, tenant_id)
            if not existing_state:
                raise TaxonomyNotFoundException(f"State with ID {state_id} not found")
            
            success = self.repository.delete_state(state_id, tenant_id)
            if not success:
                raise TaxonomyNotFoundException(f"State with ID {state_id} not found")
            
            logger.info(f"✅ Deleted state ID: {state_id}")
            return {"message": "State deleted successfully"}
        except Exception as e:
            logger.error(f"❌ Error deleting state {state_id}: {str(e)}")
            raise

    # ==================== HELPER METHODS ====================

    def _build_continent_response(self, continent, include_children: bool = False) -> ContinentResponse:
        counts = self.repository.get_geographic_counts(continent, UUID(continent.tenant_id))
        
        response_data = {
            "id": continent.id,
            "name": continent.name,
            "continentCode": continent.continentCode,
            "areaSqKm": float(continent.areaSqKm) if continent.areaSqKm else None,
            "description": continent.description,
            "createdAt": continent.createdAt,
            "updatedAt": continent.updatedAt,
            "_count": ContinentCount(**counts)
        }
        
        return ContinentResponse(**response_data)

    def _build_country_response(self, country, include_children: bool = False, include_parent: bool = True) -> CountryResponse:
        counts = self.repository.get_geographic_counts(country, UUID(country.tenant_id))
        
        response_data = {
            "id": country.id,
            "continentId": country.continentId,
            "name": country.name,
            "countryCodeIso2": country.countryCodeIso2,
            "countryCodeIso3": country.countryCodeIso3,
            "countryCodeNumeric": country.countryCodeNumeric,
            "capitalCity": country.capitalCity,
            "currencyCode": country.currencyCode,
            "phoneCode": country.phoneCode,
            "areaSqKm": float(country.areaSqKm) if country.areaSqKm else None,
            "population": int(country.population) if country.population else None,
            "latitude": float(country.latitude) if country.latitude else None,
            "longitude": float(country.longitude) if country.longitude else None,
            "timezone": country.timezone,
            "isActive": country.isActive,
            "createdAt": country.createdAt,
            "updatedAt": country.updatedAt,
            "_count": CountryCount(**counts)
        }
        
        if include_parent and hasattr(country, 'continent') and country.continent:
            response_data["continent"] = self._build_continent_response(country.continent, include_children=False)
        
        return CountryResponse(**response_data)

    def _build_state_response(self, state, include_children: bool = False, include_parent: bool = True) -> StateProvinceResponse:
        counts = self.repository.get_geographic_counts(state, UUID(state.tenant_id))
        
        response_data = {
            "id": state.id,
            "countryId": state.countryId,
            "name": state.name,
            "stateCode": state.stateCode,
            "stateType": state.stateType,
            "capitalCity": state.capitalCity,
            "areaSqKm": float(state.areaSqKm) if state.areaSqKm else None,
            "population": int(state.population) if state.population else None,
            "latitude": float(state.latitude) if state.latitude else None,
            "longitude": float(state.longitude) if state.longitude else None,
            "isActive": state.isActive,
            "createdAt": state.createdAt,
            "updatedAt": state.updatedAt,
            "_count": StateProvinceCount(**counts)
        }
        
        if include_parent and hasattr(state, 'country') and state.country:
            response_data["country"] = self._build_country_response(state.country, include_children=False, include_parent=True)
        
        return StateProvinceResponse(**response_data)

    # ==================== DISTRICT METHODS ====================

    def create_district(self, data: CreateDistrictDto, tenant_id: UUID) -> DistrictResponse:
        try:
            logger.debug(f"🏢 Creating district with data: {data.model_dump()}")
            
            # Validate state exists
            if not self.repository.state_exists(data.stateProvinceId, tenant_id):
                raise TaxonomyValidationException(f"State with ID {data.stateProvinceId} not found")
            
            district_data = data.model_dump()
            district = self.repository.create_district(district_data, tenant_id)
            
            logger.info(f"✅ Created district: {district.name} (ID: {district.id})")
            return self._build_district_response(district, include_children=False, include_parent=True)
            
        except IntegrityError as e:
            logger.error(f"❌ IntegrityError creating district: {str(e)}")
            raise TaxonomyValidationException(f"District with name '{data.name}' already exists in this state")
        except Exception as e:
            logger.error(f"❌ Error creating district: {str(e)}")
            raise

    def find_districts_by_state(self, state_id: int, tenant_id: UUID) -> List[DistrictResponse]:
        try:
            districts = self.repository.get_districts_by_state(state_id, tenant_id)
            return [self._build_district_response(district, include_children=False, include_parent=True) for district in districts]
        except Exception as e:
            logger.error(f"❌ Error fetching districts for state {state_id}: {str(e)}")
            raise

    def find_all_districts(
        self, 
        tenant_id: UUID, 
        skip: int = 0, 
        take: int = 50, 
        search: Optional[str] = None
    ) -> DistrictPaginatedResponse:
        try:
            data, total = self.repository.get_all_districts(tenant_id, skip, take, search)
            
            district_responses = [self._build_district_response(district, include_children=False, include_parent=True) for district in data]
            
            page = (skip // take) + 1 if take > 0 else 1
            total_pages = (total + take - 1) // take if take > 0 else 1
            
            return DistrictPaginatedResponse(
                data=district_responses,
                total=total,
                page=page,
                pageSize=take,
                totalPages=total_pages
            )
        except Exception as e:
            logger.error(f"❌ Error fetching districts: {str(e)}")
            raise

    def find_one_district(self, district_id: int, tenant_id: UUID) -> DistrictResponse:
        try:
            district = self.repository.get_district_by_id(district_id, tenant_id)
            if not district:
                raise TaxonomyNotFoundException(f"District with ID {district_id} not found")
            return self._build_district_response(district, include_children=False, include_parent=True)
        except Exception as e:
            logger.error(f"❌ Error fetching district {district_id}: {str(e)}")
            raise

    def update_district(self, district_id: int, data: UpdateDistrictDto, tenant_id: UUID) -> DistrictResponse:
        try:
            existing_district = self.repository.get_district_by_id(district_id, tenant_id)
            if not existing_district:
                raise TaxonomyNotFoundException(f"District with ID {district_id} not found")
            
            update_data = data.model_dump(exclude_unset=True)
            district = self.repository.update_district(district_id, update_data, tenant_id)
            
            logger.info(f"✅ Updated district: {district.name} (ID: {district.id})")
            return self._build_district_response(district, include_children=False, include_parent=True)
        except Exception as e:
            logger.error(f"❌ Error updating district {district_id}: {str(e)}")
            raise

    def remove_district(self, district_id: int, tenant_id: UUID) -> Dict[str, Any]:
        try:
            existing_district = self.repository.get_district_by_id(district_id, tenant_id)
            if not existing_district:
                raise TaxonomyNotFoundException(f"District with ID {district_id} not found")
            
            success = self.repository.delete_district(district_id, tenant_id)
            if not success:
                raise TaxonomyNotFoundException(f"District with ID {district_id} not found")
            
            logger.info(f"✅ Deleted district ID: {district_id}")
            return {"message": "District deleted successfully"}
        except Exception as e:
            logger.error(f"❌ Error deleting district {district_id}: {str(e)}")
            raise

    # ==================== CITY METHODS ====================

    def create_city(self, data: CreateCityDto, tenant_id: UUID) -> CityResponse:
        try:
            logger.debug(f"🏙️ Creating city with data: {data.model_dump()}")
            
            # Validate district exists
            if not self.repository.district_exists(data.districtId, tenant_id):
                raise TaxonomyValidationException(f"District with ID {data.districtId} not found")
            
            city_data = data.model_dump()
            city = self.repository.create_city(city_data, tenant_id)
            
            logger.info(f"✅ Created city: {city.name} (ID: {city.id})")
            return self._build_city_response(city, include_children=False, include_parent=True)
            
        except IntegrityError as e:
            logger.error(f"❌ IntegrityError creating city: {str(e)}")
            raise TaxonomyValidationException(f"City with name '{data.name}' already exists in this district")
        except Exception as e:
            logger.error(f"❌ Error creating city: {str(e)}")
            raise

    def find_cities_by_district(self, district_id: int, tenant_id: UUID) -> List[CityResponse]:
        try:
            cities = self.repository.get_cities_by_district(district_id, tenant_id)
            return [self._build_city_response(city, include_children=False, include_parent=True) for city in cities]
        except Exception as e:
            logger.error(f"❌ Error fetching cities for district {district_id}: {str(e)}")
            raise

    def find_all_cities(
        self, 
        tenant_id: UUID, 
        skip: int = 0, 
        take: int = 50, 
        search: Optional[str] = None
    ) -> CityPaginatedResponse:
        try:
            data, total = self.repository.get_all_cities(tenant_id, skip, take, search)
            
            city_responses = [self._build_city_response(city, include_children=False, include_parent=True) for city in data]
            
            page = (skip // take) + 1 if take > 0 else 1
            total_pages = (total + take - 1) // take if take > 0 else 1
            
            return CityPaginatedResponse(
                data=city_responses,
                total=total,
                page=page,
                pageSize=take,
                totalPages=total_pages
            )
        except Exception as e:
            logger.error(f"❌ Error fetching cities: {str(e)}")
            raise

    def find_one_city(self, city_id: int, tenant_id: UUID) -> CityResponse:
        try:
            city = self.repository.get_city_by_id(city_id, tenant_id)
            if not city:
                raise TaxonomyNotFoundException(f"City with ID {city_id} not found")
            return self._build_city_response(city, include_children=False, include_parent=True)
        except Exception as e:
            logger.error(f"❌ Error fetching city {city_id}: {str(e)}")
            raise

    def update_city(self, city_id: int, data: UpdateCityDto, tenant_id: UUID) -> CityResponse:
        try:
            existing_city = self.repository.get_city_by_id(city_id, tenant_id)
            if not existing_city:
                raise TaxonomyNotFoundException(f"City with ID {city_id} not found")
            
            update_data = data.model_dump(exclude_unset=True)
            city = self.repository.update_city(city_id, update_data, tenant_id)
            
            logger.info(f"✅ Updated city: {city.name} (ID: {city.id})")
            return self._build_city_response(city, include_children=False, include_parent=True)
        except Exception as e:
            logger.error(f"❌ Error updating city {city_id}: {str(e)}")
            raise

    def remove_city(self, city_id: int, tenant_id: UUID) -> Dict[str, Any]:
        try:
            existing_city = self.repository.get_city_by_id(city_id, tenant_id)
            if not existing_city:
                raise TaxonomyNotFoundException(f"City with ID {city_id} not found")
            
            success = self.repository.delete_city(city_id, tenant_id)
            if not success:
                raise TaxonomyNotFoundException(f"City with ID {city_id} not found")
            
            logger.info(f"✅ Deleted city ID: {city_id}")
            return {"message": "City deleted successfully"}
        except Exception as e:
            logger.error(f"❌ Error deleting city {city_id}: {str(e)}")
            raise

    # ==================== ADDITIONAL HELPER METHODS ====================

    def _build_district_response(self, district, include_children: bool = False, include_parent: bool = True) -> DistrictResponse:
        counts = self.repository.get_geographic_counts(district, UUID(district.tenant_id))
        
        response_data = {
            "id": district.id,
            "stateProvinceId": district.stateProvinceId,
            "name": district.name,
            "districtCode": district.districtCode,
            "districtType": district.districtType,
            "areaSqKm": float(district.areaSqKm) if district.areaSqKm else None,
            "population": int(district.population) if district.population else None,
            "latitude": float(district.latitude) if district.latitude else None,
            "longitude": float(district.longitude) if district.longitude else None,
            "isActive": district.isActive,
            "createdAt": district.createdAt,
            "updatedAt": district.updatedAt,
            "_count": DistrictCount(**counts)
        }
        
        if include_parent and hasattr(district, 'stateProvince') and district.stateProvince:
            response_data["stateProvince"] = self._build_state_response(district.stateProvince, include_children=False, include_parent=True)
        
        return DistrictResponse(**response_data)

    def _build_city_response(self, city, include_children: bool = False, include_parent: bool = True) -> CityResponse:
        counts = self.repository.get_geographic_counts(city, UUID(city.tenant_id))
        
        response_data = {
            "id": city.id,
            "districtId": city.districtId,
            "stateProvinceId": city.stateProvinceId,
            "countryId": city.countryId,
            "name": city.name,
            "cityType": city.cityType,
            "areaSqKm": float(city.areaSqKm) if city.areaSqKm else None,
            "population": int(city.population) if city.population else None,
            "latitude": float(city.latitude) if city.latitude is not None else None,
            "longitude": float(city.longitude) if city.longitude is not None else None,
            "elevationMeters": float(city.elevationMeters) if city.elevationMeters else None,
            "postalCodes": city.postalCodes,
            "isActive": city.isActive,
            "createdAt": city.createdAt,
            "updatedAt": city.updatedAt,
            "_count": CityCount(**counts)
        }
        
        if include_parent:
            if hasattr(city, 'district') and city.district:
                response_data["district"] = self._build_district_response(city.district, include_children=False, include_parent=False)
            if hasattr(city, 'stateProvince') and city.stateProvince:
                response_data["stateProvince"] = self._build_state_response(city.stateProvince, include_children=False, include_parent=False)
            if hasattr(city, 'country') and city.country:
                response_data["country"] = self._build_country_response(city.country, include_children=False, include_parent=False)
        
        return CityResponse(**response_data)

    # ==================== HIERARCHY METHODS ====================

    def get_hierarchy_path(self, city_id: int, tenant_id: UUID) -> Optional[HierarchyPathResponse]:
        """Get hierarchy path for a city without circular references"""
        try:
            hierarchy_data = self.repository.get_hierarchy_path(city_id, tenant_id)
            if not hierarchy_data:
                return None
            
            # Build responses without circular references
            hierarchy_response = {}
            
            if hierarchy_data.get("continent"):
                hierarchy_response["continent"] = self._build_continent_response(
                    hierarchy_data["continent"], include_children=False
                )
            
            if hierarchy_data.get("country"):
                hierarchy_response["country"] = self._build_country_response(
                    hierarchy_data["country"], include_children=False, include_parent=False
                )
            
            if hierarchy_data.get("state"):
                hierarchy_response["state"] = self._build_state_response(
                    hierarchy_data["state"], include_children=False, include_parent=False
                )
            
            if hierarchy_data.get("district"):
                hierarchy_response["district"] = self._build_district_response(
                    hierarchy_data["district"], include_children=False, include_parent=False
                )
            
            if hierarchy_data.get("city"):
                hierarchy_response["city"] = self._build_city_response(
                    hierarchy_data["city"], include_children=False, include_parent=False
                )
            
            return HierarchyPathResponse(**hierarchy_response)
            
        except Exception as e:
            logger.error(f"❌ Error building hierarchy path for city {city_id}: {str(e)}")
            raise
