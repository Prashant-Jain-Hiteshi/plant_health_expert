import logging
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from uuid import UUID
from app.repositories.taxonomy import TaxonomyRepository
from app.schemas.taxonomy import (
    KingdomCreate, KingdomUpdate, KingdomResponse,
    DivisionCreate, DivisionUpdate, DivisionResponse,
    ClassCreate, ClassUpdate, ClassResponse,
    OrderCreate, OrderUpdate, OrderResponse,
    FamilyCreate, FamilyUpdate, FamilyResponse,
    GenusCreate, GenusUpdate, GenusResponse,
    KingdomCount, DivisionCount, ClassCount, OrderCount, FamilyCount, GenusCount
)
from app.utils.exceptions import (
    TaxonomyNotFoundException, 
    TaxonomyValidationException,
    TaxonomyHasChildrenException
)

logger = logging.getLogger(__name__)

class TaxonomyService:
    def __init__(self, db: Session):
        self.db = db
        self.repository = TaxonomyRepository(db)

    def _add_count_to_kingdoms(self, kingdoms: List) -> List[KingdomResponse]:
        """Add division count to kingdoms"""
        result = []
        for kingdom in kingdoms:
            kingdom_dict = {
                "id": kingdom.id,
                "name": kingdom.name,
                "commonName": kingdom.commonName,
                "description": kingdom.description,
                "createdAt": kingdom.createdAt,
                "updatedAt": kingdom.updatedAt,
                "_count": KingdomCount(divisions=len(kingdom.divisions))
            }
            result.append(KingdomResponse(**kingdom_dict))
        return result

    def _add_count_to_divisions(self, divisions: List) -> List[DivisionResponse]:
        """Add class count to divisions"""
        result = []
        for division in divisions:
            division_dict = {
                "id": division.id,
                "kingdomId": division.kingdomId,
                "name": division.name,
                "commonName": division.commonName,
                "description": division.description,
                "createdAt": division.createdAt,
                "updatedAt": division.updatedAt,
                "kingdom": division.kingdom,
                "_count": DivisionCount(classes=len(division.classes) if hasattr(division, 'classes') and division.classes else 0)
            }
            result.append(DivisionResponse(**division_dict))
        return result

    def _add_count_to_classes(self, classes: List) -> List[ClassResponse]:
        """Add order count to classes"""
        result = []
        for class_obj in classes:
            class_dict = {
                "id": class_obj.id,
                "divisionId": class_obj.divisionId,
                "name": class_obj.name,
                "commonName": class_obj.commonName,
                "description": class_obj.description,
                "createdAt": class_obj.createdAt,
                "updatedAt": class_obj.updatedAt,
                "division": class_obj.division,
                "_count": ClassCount(orders=len(class_obj.orders) if hasattr(class_obj, 'orders') and class_obj.orders else 0)
            }
            result.append(ClassResponse(**class_dict))
        return result

    def _add_count_to_orders(self, orders: List) -> List[OrderResponse]:
        """Add family count to orders"""
        result = []
        for order in orders:
            order_dict = {
                "id": order.id,
                "classId": order.classId,
                "name": order.name,
                "commonName": order.commonName,
                "description": order.description,
                "createdAt": order.createdAt,
                "updatedAt": order.updatedAt,
                "class": order.class_,
                "_count": OrderCount(families=len(order.families) if hasattr(order, 'families') and order.families else 0)
            }
            result.append(OrderResponse(**order_dict))
        return result

    def _add_count_to_families(self, families: List) -> List[FamilyResponse]:
        """Add genera count to families"""
        result = []
        for family in families:
            family_dict = {
                "id": family.id,
                "orderId": family.orderId,
                "name": family.name,
                "commonName": family.commonName,
                "description": family.description,
                "createdAt": family.createdAt,
                "updatedAt": family.updatedAt,
                "order": family.order,
                "_count": FamilyCount(genera=len(family.genera) if hasattr(family, 'genera') and family.genera else 0)
            }
            result.append(FamilyResponse(**family_dict))
        return result

    def _add_count_to_genera(self, genera: List) -> List[GenusResponse]:
        """Add plant species count to genera"""
        result = []
        for genus in genera:
            genus_dict = {
                "id": genus.id,
                "familyId": genus.familyId,
                "name": genus.name,
                "commonName": genus.commonName,
                "description": genus.description,
                "createdAt": genus.createdAt,
                "updatedAt": genus.updatedAt,
                "family": genus.family,
                "_count": GenusCount(plantSpecies=0),  # Default to 0 since PlantSpecies not implemented
                "plantSpecies": []
            }
            result.append(GenusResponse(**genus_dict))
        return result

    # Kingdom operations
    def create_kingdom(self, data: KingdomCreate, tenant_id: UUID) -> KingdomResponse:
        try:
            kingdom_data = data.model_dump()
            kingdom = self.repository.create_kingdom(kingdom_data, tenant_id)
            logger.info(f"✅ Created kingdom: {kingdom.name} (ID: {kingdom.id}) for tenant: {tenant_id}")
            return KingdomResponse.model_validate(kingdom)
        except IntegrityError as e:
            logger.error(f"❌ Kingdom creation failed - duplicate name: {data.name}")
            raise TaxonomyValidationException(f"Kingdom with name '{data.name}' already exists")
        except Exception as e:
            logger.error(f"❌ Unexpected error creating kingdom: {str(e)}")
            raise

    def find_all_kingdoms(self, tenant_id: UUID) -> List[KingdomResponse]:
        kingdoms = self.repository.get_kingdoms_with_count(tenant_id)
        return self._add_count_to_kingdoms(kingdoms)

    def find_one_kingdom(self, kingdom_id: int, tenant_id: UUID) -> KingdomResponse:
        kingdom = self.repository.get_kingdom_by_id(kingdom_id, tenant_id)
        if not kingdom:
            raise TaxonomyNotFoundException(f"Kingdom with ID {kingdom_id} not found")
        return KingdomResponse.model_validate(kingdom)

    def update_kingdom(self, kingdom_id: int, data: KingdomUpdate, tenant_id: UUID) -> KingdomResponse:
        try:
            update_data = data.model_dump(exclude_unset=True)
            kingdom = self.repository.update_kingdom(kingdom_id, update_data, tenant_id)
            if not kingdom:
                raise TaxonomyNotFoundException(f"Kingdom with ID {kingdom_id} not found")
            logger.info(f"✅ Updated kingdom: {kingdom.name} (ID: {kingdom.id})")
            return KingdomResponse.model_validate(kingdom)
        except IntegrityError as e:
            logger.error(f"❌ Kingdom update failed - duplicate name: {data.name}")
            raise TaxonomyValidationException(f"Kingdom with name '{data.name}' already exists")

    def remove_kingdom(self, kingdom_id: int, tenant_id: UUID) -> Dict[str, Any]:
        if self.repository.kingdom_has_children(kingdom_id, tenant_id):
            raise TaxonomyHasChildrenException("Cannot delete kingdom that has divisions")
        
        success = self.repository.delete_kingdom(kingdom_id, tenant_id)
        if not success:
            raise TaxonomyNotFoundException(f"Kingdom with ID {kingdom_id} not found")
        
        logger.info(f"✅ Deleted kingdom ID: {kingdom_id}")
        return {"message": "Kingdom deleted successfully"}

    # Division operations
    def create_division(self, data: DivisionCreate, tenant_id: UUID) -> DivisionResponse:
        try:
            logger.debug(f"🔍 Creating division with data: {data.model_dump()}")
            logger.debug(f"🔍 Tenant ID: {tenant_id}")
            division_data = data.model_dump()
            division = self.repository.create_division(division_data, tenant_id)
            logger.info(f"✅ Created division: {division.name} (ID: {division.id})")
            return DivisionResponse.model_validate(division)
        except IntegrityError as e:
            logger.error(f"❌ IntegrityError creating division: {str(e)}")
            logger.error(f"❌ Division data: {data.model_dump()}")
            logger.error(f"❌ Tenant ID: {tenant_id}")
            import traceback
            logger.error(f"❌ Full IntegrityError traceback: {traceback.format_exc()}")
            raise TaxonomyValidationException(f"Division with name '{data.name}' already exists in this kingdom or invalid kingdom ID")
        except Exception as e:
            logger.error(f"❌ Unexpected error creating division: {str(e)}")
            logger.error(f"❌ Exception type: {type(e).__name__}")
            logger.error(f"❌ Division data: {data.model_dump()}")
            import traceback
            logger.error(f"❌ Full traceback: {traceback.format_exc()}")
            raise  # Let the actual exception bubble up instead of wrapping it

    def find_all_divisions(self, tenant_id: UUID, kingdom_id: Optional[int] = None) -> List[DivisionResponse]:
        divisions = self.repository.get_all_divisions(tenant_id, kingdom_id)
        return self._add_count_to_divisions(divisions)

    def find_one_division(self, division_id: int, tenant_id: UUID) -> DivisionResponse:
        division = self.repository.get_division_by_id(division_id, tenant_id)
        if not division:
            raise TaxonomyNotFoundException(f"Division with ID {division_id} not found")
        return DivisionResponse.model_validate(division)

    def update_division(self, division_id: int, data: DivisionUpdate, tenant_id: UUID) -> DivisionResponse:
        try:
            update_data = data.model_dump(exclude_unset=True)
            division = self.repository.update_division(division_id, update_data, tenant_id)
            if not division:
                raise TaxonomyNotFoundException(f"Division with ID {division_id} not found")
            logger.info(f"✅ Updated division: {division.name} (ID: {division.id})")
            return DivisionResponse.model_validate(division)
        except IntegrityError as e:
            raise TaxonomyValidationException(f"Division with name '{data.name}' already exists in this kingdom")

    def remove_division(self, division_id: int, tenant_id: UUID) -> Dict[str, Any]:
        if self.repository.division_has_children(division_id, tenant_id):
            raise TaxonomyHasChildrenException("Cannot delete division that has classes")
        
        success = self.repository.delete_division(division_id, tenant_id)
        if not success:
            raise TaxonomyNotFoundException(f"Division with ID {division_id} not found")
        
        logger.info(f"✅ Deleted division ID: {division_id}")
        return {"message": "Division deleted successfully"}

    # Class operations
    def create_class(self, data: ClassCreate, tenant_id: UUID) -> ClassResponse:
        try:
            class_data = data.model_dump()
            class_obj = self.repository.create_class(class_data, tenant_id)
            logger.info(f"✅ Created class: {class_obj.name} (ID: {class_obj.id})")
            return ClassResponse.model_validate(class_obj)
        except IntegrityError as e:
            raise TaxonomyValidationException(f"Class with name '{data.name}' already exists in this division")

    def find_all_classes(self, tenant_id: UUID, division_id: Optional[int] = None) -> List[ClassResponse]:
        classes = self.repository.get_all_classes(tenant_id, division_id)
        return self._add_count_to_classes(classes)

    def find_one_class(self, class_id: int, tenant_id: UUID) -> ClassResponse:
        class_obj = self.repository.get_class_by_id(class_id, tenant_id)
        if not class_obj:
            raise TaxonomyNotFoundException(f"Class with ID {class_id} not found")
        return ClassResponse.model_validate(class_obj)

    def update_class(self, class_id: int, data: ClassUpdate, tenant_id: UUID) -> ClassResponse:
        try:
            update_data = data.model_dump(exclude_unset=True)
            class_obj = self.repository.update_class(class_id, update_data, tenant_id)
            if not class_obj:
                raise TaxonomyNotFoundException(f"Class with ID {class_id} not found")
            logger.info(f"✅ Updated class: {class_obj.name} (ID: {class_obj.id})")
            return ClassResponse.model_validate(class_obj)
        except IntegrityError as e:
            raise TaxonomyValidationException(f"Class with name '{data.name}' already exists in this division")

    def remove_class(self, class_id: int, tenant_id: UUID) -> Dict[str, Any]:
        if self.repository.class_has_children(class_id, tenant_id):
            raise TaxonomyHasChildrenException("Cannot delete class that has orders")
        
        success = self.repository.delete_class(class_id, tenant_id)
        if not success:
            raise TaxonomyNotFoundException(f"Class with ID {class_id} not found")
        
        logger.info(f"✅ Deleted class ID: {class_id}")
        return {"message": "Class deleted successfully"}

    # Order operations
    def create_order(self, data: OrderCreate, tenant_id: UUID) -> OrderResponse:
        try:
            order_data = data.model_dump()
            order = self.repository.create_order(order_data, tenant_id)
            logger.info(f"✅ Created order: {order.name} (ID: {order.id})")
            return OrderResponse.model_validate(order)
        except IntegrityError as e:
            raise TaxonomyValidationException(f"Order with name '{data.name}' already exists in this class")

    def find_all_orders(self, tenant_id: UUID, class_id: Optional[int] = None) -> List[OrderResponse]:
        orders = self.repository.get_all_orders(tenant_id, class_id)
        return self._add_count_to_orders(orders)

    def find_one_order(self, order_id: int, tenant_id: UUID) -> OrderResponse:
        order = self.repository.get_order_by_id(order_id, tenant_id)
        if not order:
            raise TaxonomyNotFoundException(f"Order with ID {order_id} not found")
        return OrderResponse.model_validate(order)

    def update_order(self, order_id: int, data: OrderUpdate, tenant_id: UUID) -> OrderResponse:
        try:
            update_data = data.model_dump(exclude_unset=True)
            order = self.repository.update_order(order_id, update_data, tenant_id)
            if not order:
                raise TaxonomyNotFoundException(f"Order with ID {order_id} not found")
            logger.info(f"✅ Updated order: {order.name} (ID: {order.id})")
            return OrderResponse.model_validate(order)
        except IntegrityError as e:
            raise TaxonomyValidationException(f"Order with name '{data.name}' already exists in this class")

    def remove_order(self, order_id: int, tenant_id: UUID) -> Dict[str, Any]:
        if self.repository.order_has_children(order_id, tenant_id):
            raise TaxonomyHasChildrenException("Cannot delete order that has families")
        
        success = self.repository.delete_order(order_id, tenant_id)
        if not success:
            raise TaxonomyNotFoundException(f"Order with ID {order_id} not found")
        
        logger.info(f"✅ Deleted order ID: {order_id}")
        return {"message": "Order deleted successfully"}

    # Family operations
    def create_family(self, data: FamilyCreate, tenant_id: UUID) -> FamilyResponse:
        try:
            family_data = data.model_dump()
            family = self.repository.create_family(family_data, tenant_id)
            logger.info(f"✅ Created family: {family.name} (ID: {family.id})")
            return FamilyResponse.model_validate(family)
        except IntegrityError as e:
            raise TaxonomyValidationException(f"Family with name '{data.name}' already exists in this order")

    def find_all_families(self, tenant_id: UUID, order_id: Optional[int] = None) -> List[FamilyResponse]:
        families = self.repository.get_all_families(tenant_id, order_id)
        return self._add_count_to_families(families)

    def find_one_family(self, family_id: int, tenant_id: UUID) -> FamilyResponse:
        family = self.repository.get_family_by_id(family_id, tenant_id)
        if not family:
            raise TaxonomyNotFoundException(f"Family with ID {family_id} not found")
        return FamilyResponse.model_validate(family)

    def update_family(self, family_id: int, data: FamilyUpdate, tenant_id: UUID) -> FamilyResponse:
        try:
            update_data = data.model_dump(exclude_unset=True)
            family = self.repository.update_family(family_id, update_data, tenant_id)
            if not family:
                raise TaxonomyNotFoundException(f"Family with ID {family_id} not found")
            logger.info(f"✅ Updated family: {family.name} (ID: {family.id})")
            return FamilyResponse.model_validate(family)
        except IntegrityError as e:
            raise TaxonomyValidationException(f"Family with name '{data.name}' already exists in this order")

    def remove_family(self, family_id: int, tenant_id: UUID) -> Dict[str, Any]:
        if self.repository.family_has_children(family_id, tenant_id):
            raise TaxonomyHasChildrenException("Cannot delete family that has genera")
        
        success = self.repository.delete_family(family_id, tenant_id)
        if not success:
            raise TaxonomyNotFoundException(f"Family with ID {family_id} not found")
        
        logger.info(f"✅ Deleted family ID: {family_id}")
        return {"message": "Family deleted successfully"}

    # Genus operations
    def create_genus(self, data: GenusCreate, tenant_id: UUID) -> GenusResponse:
        try:
            genus_data = data.model_dump()
            genus = self.repository.create_genus(genus_data, tenant_id)
            logger.info(f"✅ Created genus: {genus.name} (ID: {genus.id})")
            return GenusResponse.model_validate(genus)
        except IntegrityError as e:
            raise TaxonomyValidationException(f"Genus with name '{data.name}' already exists in this family")

    def find_all_genera(self, tenant_id: UUID, family_id: Optional[int] = None) -> List[GenusResponse]:
        genera = self.repository.get_all_genera(tenant_id, family_id)
        return self._add_count_to_genera(genera)

    def find_one_genus(self, genus_id: int, tenant_id: UUID) -> GenusResponse:
        genus = self.repository.get_genus_by_id(genus_id, tenant_id)
        if not genus:
            raise TaxonomyNotFoundException(f"Genus with ID {genus_id} not found")
        return GenusResponse.model_validate(genus)

    def update_genus(self, genus_id: int, data: GenusUpdate, tenant_id: UUID) -> GenusResponse:
        try:
            update_data = data.model_dump(exclude_unset=True)
            genus = self.repository.update_genus(genus_id, update_data, tenant_id)
            if not genus:
                raise TaxonomyNotFoundException(f"Genus with ID {genus_id} not found")
            logger.info(f"✅ Updated genus: {genus.name} (ID: {genus.id})")
            return GenusResponse.model_validate(genus)
        except IntegrityError as e:
            raise TaxonomyValidationException(f"Genus with name '{data.name}' already exists in this family")

    def remove_genus(self, genus_id: int, tenant_id: UUID) -> Dict[str, Any]:
        if self.repository.genus_has_children(genus_id, tenant_id):
            raise TaxonomyHasChildrenException("Cannot delete genus that has plant species")
        
        success = self.repository.delete_genus(genus_id, tenant_id)
        if not success:
            raise TaxonomyNotFoundException(f"Genus with ID {genus_id} not found")
        
        logger.info(f"✅ Deleted genus ID: {genus_id}")
        return {"message": "Genus deleted successfully"}

    # Taxonomy tree
    def get_taxonomy_tree(self, tenant_id: UUID) -> List[KingdomResponse]:
        kingdoms = self.repository.get_taxonomy_tree(tenant_id)
        return [KingdomResponse.model_validate(kingdom) for kingdom in kingdoms]
