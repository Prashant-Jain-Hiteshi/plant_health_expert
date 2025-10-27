from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

# Base schemas for common fields
class TaxonomyBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    commonName: Optional[str] = Field(None, max_length=255)
    description: Optional[str] = None

class TaxonomyCreate(TaxonomyBase):
    pass

class TaxonomyUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    commonName: Optional[str] = Field(None, max_length=255)
    description: Optional[str] = None

# Count schema for _count fields
class CountSchema(BaseModel):
    pass

# Kingdom schemas
class KingdomCreate(TaxonomyCreate):
    pass

class KingdomUpdate(TaxonomyUpdate):
    pass

class KingdomCount(CountSchema):
    divisions: int

class KingdomResponse(TaxonomyBase):
    id: int
    createdAt: datetime
    updatedAt: datetime
    _count: Optional[KingdomCount] = None

    class Config:
        from_attributes = True

# Division schemas
class DivisionCreate(TaxonomyCreate):
    kingdomId: int

class DivisionUpdate(TaxonomyUpdate):
    kingdomId: Optional[int] = None

class DivisionCount(CountSchema):
    classes: int

class DivisionResponse(TaxonomyBase):
    id: int
    kingdomId: int
    createdAt: datetime
    updatedAt: datetime
    kingdom: Optional['KingdomResponse'] = None
    _count: Optional[DivisionCount] = None

    class Config:
        from_attributes = True

# Class schemas
class ClassCreate(TaxonomyCreate):
    divisionId: int

class ClassUpdate(TaxonomyUpdate):
    divisionId: Optional[int] = None

class ClassCount(CountSchema):
    orders: int

class ClassResponse(TaxonomyBase):
    id: int
    divisionId: int
    createdAt: datetime
    updatedAt: datetime
    division: Optional['DivisionResponse'] = None
    _count: Optional[ClassCount] = None

    class Config:
        from_attributes = True

# Order schemas
class OrderCreate(TaxonomyCreate):
    classId: int

class OrderUpdate(TaxonomyUpdate):
    classId: Optional[int] = None

class OrderCount(CountSchema):
    families: int

class OrderResponse(TaxonomyBase):
    id: int
    classId: int
    createdAt: datetime
    updatedAt: datetime
    class_: Optional['ClassResponse'] = Field(None, alias='class')
    _count: Optional[OrderCount] = None

    class Config:
        from_attributes = True

# Family schemas
class FamilyCreate(TaxonomyCreate):
    orderId: int

class FamilyUpdate(TaxonomyUpdate):
    orderId: Optional[int] = None

class FamilyCount(CountSchema):
    genera: int

class FamilyResponse(TaxonomyBase):
    id: int
    orderId: int
    createdAt: datetime
    updatedAt: datetime
    order: Optional['OrderResponse'] = None
    _count: Optional[FamilyCount] = None

    class Config:
        from_attributes = True

# Genus schemas
class GenusCreate(TaxonomyCreate):
    familyId: int

class GenusUpdate(TaxonomyUpdate):
    familyId: Optional[int] = None

class GenusCount(CountSchema):
    plantSpecies: int = 0  # Default to 0 since PlantSpecies not implemented yet

class GenusResponse(TaxonomyBase):
    id: int
    familyId: int
    createdAt: datetime
    updatedAt: datetime
    family: Optional['FamilyResponse'] = None
    _count: Optional[GenusCount] = None

    class Config:
        from_attributes = True

# Update forward references
KingdomResponse.model_rebuild()
DivisionResponse.model_rebuild()
ClassResponse.model_rebuild()
OrderResponse.model_rebuild()
FamilyResponse.model_rebuild()
GenusResponse.model_rebuild()
