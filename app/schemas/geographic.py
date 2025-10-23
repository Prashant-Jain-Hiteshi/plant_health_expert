from pydantic import BaseModel, Field, validator
from typing import Optional, List
from datetime import datetime
from decimal import Decimal

# ==================== CONTINENT SCHEMAS ====================

class ContinentBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=50)
    continentCode: Optional[str] = Field(None, max_length=2)
    areaSqKm: Optional[float] = Field(None, ge=0)
    description: Optional[str] = None

class CreateContinentDto(ContinentBase):
    pass

class UpdateContinentDto(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=50)
    continentCode: Optional[str] = Field(None, max_length=2)
    areaSqKm: Optional[float] = Field(None, ge=0)
    description: Optional[str] = None

class ContinentCount(BaseModel):
    countries: int = 0

class ContinentResponse(ContinentBase):
    id: int
    createdAt: datetime
    updatedAt: datetime
    _count: Optional[ContinentCount] = None
    countries: Optional[List['CountryResponse']] = None

    class Config:
        from_attributes = True

# ==================== COUNTRY SCHEMAS ====================

class CountryBase(BaseModel):
    continentId: int
    name: str = Field(..., min_length=1, max_length=100)
    countryCodeIso2: Optional[str] = Field(None, max_length=2)
    countryCodeIso3: Optional[str] = Field(None, max_length=3)
    countryCodeNumeric: Optional[str] = Field(None, max_length=3)
    capitalCity: Optional[str] = Field(None, max_length=100)
    currencyCode: Optional[str] = Field(None, max_length=3)
    phoneCode: Optional[str] = Field(None, max_length=10)
    areaSqKm: Optional[float] = Field(None, ge=0)
    population: Optional[int] = Field(None, ge=0)
    latitude: Optional[float] = Field(None, ge=-90, le=90)
    longitude: Optional[float] = Field(None, ge=-180, le=180)
    timezone: Optional[str] = Field(None, max_length=50)
    isActive: Optional[bool] = True

class CreateCountryDto(CountryBase):
    pass

class UpdateCountryDto(BaseModel):
    continentId: Optional[int] = None
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    countryCodeIso2: Optional[str] = Field(None, max_length=2)
    countryCodeIso3: Optional[str] = Field(None, max_length=3)
    countryCodeNumeric: Optional[str] = Field(None, max_length=3)
    capitalCity: Optional[str] = Field(None, max_length=100)
    currencyCode: Optional[str] = Field(None, max_length=3)
    phoneCode: Optional[str] = Field(None, max_length=10)
    areaSqKm: Optional[float] = Field(None, ge=0)
    population: Optional[int] = Field(None, ge=0)
    latitude: Optional[float] = Field(None, ge=-90, le=90)
    longitude: Optional[float] = Field(None, ge=-180, le=180)
    timezone: Optional[str] = Field(None, max_length=50)
    isActive: Optional[bool] = None

class CountryCount(BaseModel):
    stateProvinces: int = 0

class CountryResponse(CountryBase):
    id: int
    createdAt: datetime
    updatedAt: datetime
    continent: Optional[ContinentResponse] = None
    _count: Optional[CountryCount] = None
    stateProvinces: Optional[List['StateProvinceResponse']] = None

    class Config:
        from_attributes = True

# ==================== STATE/PROVINCE SCHEMAS ====================

class StateProvinceBase(BaseModel):
    countryId: int
    name: str = Field(..., min_length=1, max_length=100)
    stateCode: Optional[str] = Field(None, max_length=10)
    stateType: Optional[str] = Field(None, max_length=20)
    capitalCity: Optional[str] = Field(None, max_length=100)
    areaSqKm: Optional[float] = Field(None, ge=0)
    population: Optional[int] = Field(None, ge=0)
    latitude: Optional[float] = Field(None, ge=-90, le=90)
    longitude: Optional[float] = Field(None, ge=-180, le=180)
    isActive: Optional[bool] = True

class CreateStateDto(StateProvinceBase):
    pass

class UpdateStateDto(BaseModel):
    countryId: Optional[int] = None
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    stateCode: Optional[str] = Field(None, max_length=10)
    stateType: Optional[str] = Field(None, max_length=20)
    capitalCity: Optional[str] = Field(None, max_length=100)
    areaSqKm: Optional[float] = Field(None, ge=0)
    population: Optional[int] = Field(None, ge=0)
    latitude: Optional[float] = Field(None, ge=-90, le=90)
    longitude: Optional[float] = Field(None, ge=-180, le=180)
    isActive: Optional[bool] = None

class StateProvinceCount(BaseModel):
    districts: int = 0

class StateProvinceResponse(StateProvinceBase):
    id: int
    createdAt: datetime
    updatedAt: datetime
    country: Optional[CountryResponse] = None
    _count: Optional[StateProvinceCount] = None
    districts: Optional[List['DistrictResponse']] = None

    class Config:
        from_attributes = True

# ==================== DISTRICT SCHEMAS ====================

class DistrictBase(BaseModel):
    stateProvinceId: int
    name: str = Field(..., min_length=1, max_length=100)
    districtCode: Optional[str] = Field(None, max_length=10)
    districtType: Optional[str] = Field(None, max_length=20)
    areaSqKm: Optional[float] = Field(None, ge=0)
    population: Optional[int] = Field(None, ge=0)
    latitude: Optional[float] = Field(None, ge=-90, le=90)
    longitude: Optional[float] = Field(None, ge=-180, le=180)
    isActive: Optional[bool] = True

class CreateDistrictDto(DistrictBase):
    pass

class UpdateDistrictDto(BaseModel):
    stateProvinceId: Optional[int] = None
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    districtCode: Optional[str] = Field(None, max_length=10)
    districtType: Optional[str] = Field(None, max_length=20)
    areaSqKm: Optional[float] = Field(None, ge=0)
    population: Optional[int] = Field(None, ge=0)
    latitude: Optional[float] = Field(None, ge=-90, le=90)
    longitude: Optional[float] = Field(None, ge=-180, le=180)
    isActive: Optional[bool] = None

class DistrictCount(BaseModel):
    cities: int = 0

class DistrictResponse(DistrictBase):
    id: int
    createdAt: datetime
    updatedAt: datetime
    stateProvince: Optional[StateProvinceResponse] = None
    _count: Optional[DistrictCount] = None
    cities: Optional[List['CityResponse']] = None

    class Config:
        from_attributes = True

# ==================== CITY SCHEMAS ====================

class CityBase(BaseModel):
    districtId: int
    stateProvinceId: int
    countryId: int
    name: str = Field(..., min_length=1, max_length=100)
    cityType: Optional[str] = Field(None, max_length=20)
    areaSqKm: Optional[float] = Field(None, ge=0)
    population: Optional[int] = Field(None, ge=0)
    latitude: Optional[float] = Field(None, ge=-90, le=90)
    longitude: Optional[float] = Field(None, ge=-180, le=180)
    elevationMeters: Optional[float] = None
    postalCodes: Optional[List[str]] = None
    isActive: Optional[bool] = True

class CreateCityDto(CityBase):
    pass

class UpdateCityDto(BaseModel):
    districtId: Optional[int] = None
    stateProvinceId: Optional[int] = None
    countryId: Optional[int] = None
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    cityType: Optional[str] = Field(None, max_length=20)
    areaSqKm: Optional[float] = Field(None, ge=0)
    population: Optional[int] = Field(None, ge=0)
    latitude: Optional[float] = Field(None, ge=-90, le=90)
    longitude: Optional[float] = Field(None, ge=-180, le=180)
    elevationMeters: Optional[float] = None
    postalCodes: Optional[List[str]] = None
    isActive: Optional[bool] = None

class CityCount(BaseModel):
    locations: int = 0

class CityResponse(CityBase):
    id: int
    createdAt: datetime
    updatedAt: datetime
    district: Optional[DistrictResponse] = None
    stateProvince: Optional[StateProvinceResponse] = None
    country: Optional[CountryResponse] = None
    _count: Optional[CityCount] = None
    locations: Optional[List[dict]] = None

    class Config:
        from_attributes = True

# ==================== PAGINATED RESPONSES ====================

class ContinentPaginatedResponse(BaseModel):
    data: List[ContinentResponse]
    total: int
    page: int
    pageSize: int
    totalPages: int

class CountryPaginatedResponse(BaseModel):
    data: List[CountryResponse]
    total: int
    page: int
    pageSize: int
    totalPages: int

class StateProvincePaginatedResponse(BaseModel):
    data: List[StateProvinceResponse]
    total: int
    page: int
    pageSize: int
    totalPages: int

class DistrictPaginatedResponse(BaseModel):
    data: List[DistrictResponse]
    total: int
    page: int
    pageSize: int
    totalPages: int

class CityPaginatedResponse(BaseModel):
    data: List[CityResponse]
    total: int
    page: int
    pageSize: int
    totalPages: int

# ==================== HIERARCHY SCHEMAS ====================

class HierarchyPathResponse(BaseModel):
    continent: Optional[ContinentResponse] = None
    country: Optional[CountryResponse] = None
    state: Optional[StateProvinceResponse] = None
    district: Optional[DistrictResponse] = None
    city: Optional[CityResponse] = None

    class Config:
        from_attributes = True

# Forward reference updates will be handled in __init__.py
