import logging
from typing import List, Dict, Any, Optional
from uuid import UUID
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.repositories.location import LocationRepository
from app.schemas.location import (
    CreateLocationDto, UpdateLocationDto, LocationResponse, LocationCount,
    LocationPaginatedResponse, LocationGeographicResponse, LocationStatistics
)
from app.utils.exceptions import (
    TaxonomyNotFoundException,
    TaxonomyValidationException
)

logger = logging.getLogger(__name__)


class LocationService:
    def __init__(self, db: Session):
        self.db = db
        self.repository = LocationRepository(db)

    def create_location(self, data: CreateLocationDto, tenant_id: UUID) -> LocationResponse:
        try:
            logger.debug(f"📍 Creating location with data: {data.model_dump()}")
            
            # Check for duplicate location name
            existing_location = self.repository.get_location_by_name_and_city(
                data.name, data.cityId, tenant_id
            )
            if existing_location:
                location_type = "in this city" if data.cityId else "global"
                raise TaxonomyValidationException(f"A {location_type} location with name '{data.name}' already exists")
            
            # Validate city exists if provided
            if data.cityId and not self.repository.city_exists(data.cityId, tenant_id):
                raise TaxonomyValidationException(f"City with ID {data.cityId} not found")
            
            # Validate coordinates
            self._validate_coordinates(data.latitude, data.longitude)
            
            location_data = data.model_dump()
            location = self.repository.create_location(location_data, tenant_id)
            
            logger.info(f"✅ Created location: {location.name} (ID: {location.id})")
            return self._build_location_response(location)
            
        except IntegrityError as e:
            logger.error(f"❌ IntegrityError creating location: {str(e)}")
            raise TaxonomyValidationException(f"Location with name '{data.name}' already exists")
        except Exception as e:
            logger.error(f"❌ Error creating location: {str(e)}")
            raise

    def find_all_locations(
        self, 
        tenant_id: UUID, 
        skip: int = 0, 
        take: int = 50, 
        search: Optional[str] = None
    ) -> LocationPaginatedResponse:
        try:
            logger.debug(f"🔍 Fetching locations - skip: {skip}, take: {take}, search: {search}")
            
            data, total = self.repository.get_all_locations(tenant_id, skip, take, search)
            
            location_responses = [self._build_location_response(location) for location in data]
            
            page = (skip // take) + 1 if take > 0 else 1
            total_pages = (total + take - 1) // take if take > 0 else 1
            
            logger.info(f"✅ Found {len(location_responses)} locations (total: {total})")
            
            return LocationPaginatedResponse(
                data=location_responses,
                total=total,
                page=page,
                pageSize=take,
                totalPages=total_pages
            )
        except Exception as e:
            logger.error(f"❌ Error fetching locations: {str(e)}")
            raise

    def find_one_location(self, location_id: int, tenant_id: UUID) -> LocationResponse:
        try:
            logger.debug(f"🔍 Fetching location ID: {location_id}")
            
            location = self.repository.get_location_by_id(location_id, tenant_id)
            if not location:
                raise TaxonomyNotFoundException(f"Location with ID {location_id} not found")
            
            logger.info(f"✅ Found location: {location.name}")
            return self._build_location_response(location)
        except Exception as e:
            logger.error(f"❌ Error fetching location {location_id}: {str(e)}")
            raise

    def update_location(self, location_id: int, data: UpdateLocationDto, tenant_id: UUID) -> LocationResponse:
        try:
            logger.debug(f"🔄 Updating location {location_id} with data: {data.model_dump(exclude_unset=True)}")
            
            # Check if location exists
            existing_location = self.repository.get_location_by_id(location_id, tenant_id)
            if not existing_location:
                raise TaxonomyNotFoundException(f"Location with ID {location_id} not found")
            
            # Validate city exists if being updated
            if data.cityId is not None and not self.repository.city_exists(data.cityId, tenant_id):
                raise TaxonomyValidationException(f"City with ID {data.cityId} not found")
            
            # Validate coordinates if being updated
            if data.latitude is not None or data.longitude is not None:
                self._validate_coordinates(data.latitude, data.longitude)
            
            update_data = data.model_dump(exclude_unset=True)
            location = self.repository.update_location(location_id, update_data, tenant_id)
            
            logger.info(f"✅ Updated location: {location.name} (ID: {location.id})")
            return self._build_location_response(location)
        except Exception as e:
            logger.error(f"❌ Error updating location {location_id}: {str(e)}")
            raise

    def remove_location(self, location_id: int, tenant_id: UUID) -> Dict[str, Any]:
        try:
            logger.debug(f"🗑️ Deleting location ID: {location_id}")
            
            # Check if location exists
            existing_location = self.repository.get_location_by_id(location_id, tenant_id)
            if not existing_location:
                raise TaxonomyNotFoundException(f"Location with ID {location_id} not found")
            
            success = self.repository.delete_location(location_id, tenant_id)
            if not success:
                raise TaxonomyNotFoundException(f"Location with ID {location_id} not found")
            
            logger.info(f"✅ Deleted location ID: {location_id}")
            return {"message": "Location deleted successfully"}
        except Exception as e:
            logger.error(f"❌ Error deleting location {location_id}: {str(e)}")
            raise

    def find_by_geography(self, filters: Dict[str, Any], tenant_id: UUID) -> LocationGeographicResponse:
        try:
            logger.debug(f"🌍 Fetching locations by geography: {filters}")
            
            # Add tenant_id to filters
            filters_with_tenant = {**filters}
            
            data, total = self.repository.find_by_geography(filters_with_tenant, tenant_id)
            
            location_responses = [self._build_location_response(location) for location in data]
            
            skip = filters.get('skip', 0)
            take = filters.get('take', 50)
            page = (skip // take) + 1 if take > 0 else 1
            total_pages = (total + take - 1) // take if take > 0 else 1
            
            logger.info(f"✅ Found {len(location_responses)} locations by geography (total: {total})")
            
            return LocationGeographicResponse(
                data=location_responses,
                total=total,
                page=page,
                pageSize=take,
                totalPages=total_pages
            )
        except Exception as e:
            logger.error(f"❌ Error fetching locations by geography: {str(e)}")
            raise

    def find_with_hierarchy(self, location_id: int, tenant_id: UUID) -> LocationResponse:
        try:
            logger.debug(f"🏗️ Fetching location {location_id} with hierarchy")
            
            location = self.repository.find_with_hierarchy(location_id, tenant_id)
            if not location:
                raise TaxonomyNotFoundException(f"Location with ID {location_id} not found")
            
            logger.info(f"✅ Found location with hierarchy: {location.name}")
            return self._build_location_response(location)
        except Exception as e:
            logger.error(f"❌ Error fetching location with hierarchy {location_id}: {str(e)}")
            raise

    def find_by_city(self, city_id: int, tenant_id: UUID, skip: int = 0, take: int = 50) -> LocationPaginatedResponse:
        try:
            logger.debug(f"🏙️ Fetching locations for city {city_id}")
            
            data, total = self.repository.find_by_city(city_id, tenant_id, skip, take)
            
            location_responses = [self._build_location_response(location) for location in data]
            
            page = (skip // take) + 1 if take > 0 else 1
            total_pages = (total + take - 1) // take if take > 0 else 1
            
            logger.info(f"✅ Found {len(location_responses)} locations for city {city_id} (total: {total})")
            
            return LocationPaginatedResponse(
                data=location_responses,
                total=total,
                page=page,
                pageSize=take,
                totalPages=total_pages
            )
        except Exception as e:
            logger.error(f"❌ Error fetching locations for city {city_id}: {str(e)}")
            raise

    def get_location_stats(self, tenant_id: UUID) -> LocationStatistics:
        try:
            logger.debug(f"📊 Fetching location statistics for tenant: {tenant_id}")
            
            stats = self.repository.get_location_statistics(tenant_id)
            
            logger.info(f"✅ Retrieved location statistics: {stats['totalLocations']} total locations")
            return LocationStatistics(**stats)
        except Exception as e:
            logger.error(f"❌ Error fetching location statistics: {str(e)}")
            raise

    def _validate_coordinates(self, latitude: Optional[float], longitude: Optional[float]):
        """Validate coordinate values"""
        if latitude is not None:
            if latitude < -90 or latitude > 90:
                raise TaxonomyValidationException("Latitude must be between -90 and 90 degrees")
        
        if longitude is not None:
            if longitude < -180 or longitude > 180:
                raise TaxonomyValidationException("Longitude must be between -180 and 180 degrees")

    def _build_location_response(self, location) -> LocationResponse:
        """Build LocationResponse with proper relationships and counts"""
        
        # Get counts for related entities
        counts = self.repository.get_location_counts(location)
        
        # Convert to response format
        response_data = {
            "id": location.id,
            "name": location.name,
            "description": location.description,
            "latitude": float(location.latitude) if location.latitude else None,
            "longitude": float(location.longitude) if location.longitude else None,
            "altitude": float(location.altitude) if location.altitude else None,
            "cityId": location.cityId,
            "createdAt": location.createdAt,
            "updatedAt": location.updatedAt,
            "_count": LocationCount(**counts)
        }
        
        # Add city relationship if loaded (without nested relationships to prevent circular references)
        if hasattr(location, 'city') and location.city:
            city = location.city
            response_data["city"] = {
                "id": city.id,
                "districtId": city.districtId,
                "stateProvinceId": city.stateProvinceId,
                "countryId": city.countryId,
                "name": city.name,
                "cityType": city.cityType,
                "areaSqKm": float(city.areaSqKm) if city.areaSqKm else None,
                "population": int(city.population) if city.population else None,
                "latitude": float(city.latitude) if city.latitude else None,
                "longitude": float(city.longitude) if city.longitude else None,
                "elevationMeters": float(city.elevationMeters) if city.elevationMeters else None,
                "postalCodes": city.postalCodes,
                "isActive": city.isActive,
                "createdAt": city.createdAt,
                "updatedAt": city.updatedAt,
                # Don't include nested relationships to prevent circular references
                "district": None,
                "stateProvince": None,
                "country": None,
                "_count": {"locations": 0}
            }
        
        return LocationResponse(**response_data)
