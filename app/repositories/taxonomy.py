import logging
from typing import List, Optional
from sqlalchemy.orm import Session, selectinload, joinedload
from sqlalchemy import func, and_
from uuid import UUID
from app.models.kingdom import Kingdom
from app.models.division import Division
from app.models.taxonomy_class import Class
from app.models.order import Order
from app.models.family import Family
from app.models.genus import Genus

logger = logging.getLogger(__name__)

class TaxonomyRepository:
    def __init__(self, db: Session):
        self.db = db

    # Kingdom operations
    def create_kingdom(self, data: dict, tenant_id: UUID) -> Kingdom:
        kingdom = Kingdom(**data, tenant_id=tenant_id)
        self.db.add(kingdom)
        self.db.commit()
        self.db.refresh(kingdom)
        return kingdom

    def get_all_kingdoms(self, tenant_id: UUID) -> List[Kingdom]:
        return self.db.query(Kingdom).filter(
            Kingdom.tenant_id == tenant_id
        ).order_by(Kingdom.name.asc()).all()

    def get_kingdoms_with_count(self, tenant_id: UUID) -> List[Kingdom]:
        return self.db.query(Kingdom).filter(
            Kingdom.tenant_id == tenant_id
        ).options(
            selectinload(Kingdom.divisions)
        ).order_by(Kingdom.name.asc()).all()

    def get_kingdom_by_id(self, kingdom_id: int, tenant_id: UUID) -> Optional[Kingdom]:
        return self.db.query(Kingdom).filter(
            and_(Kingdom.id == kingdom_id, Kingdom.tenant_id == tenant_id)
        ).options(selectinload(Kingdom.divisions)).first()

    def update_kingdom(self, kingdom_id: int, data: dict, tenant_id: UUID) -> Optional[Kingdom]:
        kingdom = self.db.query(Kingdom).filter(
            and_(Kingdom.id == kingdom_id, Kingdom.tenant_id == tenant_id)
        ).first()
        if kingdom:
            for key, value in data.items():
                setattr(kingdom, key, value)
            self.db.commit()
            self.db.refresh(kingdom)
        return kingdom

    def delete_kingdom(self, kingdom_id: int, tenant_id: UUID) -> bool:
        kingdom = self.db.query(Kingdom).filter(
            and_(Kingdom.id == kingdom_id, Kingdom.tenant_id == tenant_id)
        ).first()
        if kingdom:
            self.db.delete(kingdom)
            self.db.commit()
            return True
        return False

    def kingdom_has_children(self, kingdom_id: int, tenant_id: UUID) -> bool:
        count = self.db.query(Division).filter(
            and_(Division.kingdomId == kingdom_id, Division.tenant_id == tenant_id)
        ).count()
        return count > 0

    # Division operations
    def create_division(self, data: dict, tenant_id: UUID) -> Division:
        try:
            logger.debug(f"🔍 Repository: Creating division with data: {data}")
            logger.debug(f"🔍 Repository: Tenant ID: {tenant_id}")
            division = Division(**data, tenant_id=tenant_id)
            logger.debug(f"🔍 Repository: Division object created: {division.__dict__}")
            self.db.add(division)
            logger.debug(f"🔍 Repository: Division added to session")
            self.db.commit()
            logger.debug(f"🔍 Repository: Division committed to database")
            self.db.refresh(division)
            logger.debug(f"🔍 Repository: Division refreshed, ID: {division.id}")
            return division
        except Exception as e:
            logger.error(f"❌ Repository error creating division: {str(e)}")
            logger.error(f"❌ Repository data: {data}")
            logger.error(f"❌ Repository tenant_id: {tenant_id}")
            self.db.rollback()
            raise

    def get_all_divisions(self, tenant_id: UUID, kingdom_id: Optional[int] = None) -> List[Division]:
        query = self.db.query(Division).filter(Division.tenant_id == tenant_id)
        if kingdom_id:
            query = query.filter(Division.kingdomId == kingdom_id)
        return query.options(
            joinedload(Division.kingdom)
        ).order_by(Division.name.asc()).all()

    def get_division_by_id(self, division_id: int, tenant_id: UUID) -> Optional[Division]:
        return self.db.query(Division).filter(
            and_(Division.id == division_id, Division.tenant_id == tenant_id)
        ).options(
            joinedload(Division.kingdom),
            selectinload(Division.classes)
        ).first()

    def update_division(self, division_id: int, data: dict, tenant_id: UUID) -> Optional[Division]:
        division = self.db.query(Division).filter(
            and_(Division.id == division_id, Division.tenant_id == tenant_id)
        ).first()
        if division:
            for key, value in data.items():
                setattr(division, key, value)
            self.db.commit()
            self.db.refresh(division)
        return division

    def delete_division(self, division_id: int, tenant_id: UUID) -> bool:
        division = self.db.query(Division).filter(
            and_(Division.id == division_id, Division.tenant_id == tenant_id)
        ).first()
        if division:
            self.db.delete(division)
            self.db.commit()
            return True
        return False

    def division_has_children(self, division_id: int, tenant_id: UUID) -> bool:
        count = self.db.query(Class).filter(
            and_(Class.divisionId == division_id, Class.tenant_id == tenant_id)
        ).count()
        return count > 0

    # Class operations
    def create_class(self, data: dict, tenant_id: UUID) -> Class:
        class_obj = Class(**data, tenant_id=tenant_id)
        self.db.add(class_obj)
        self.db.commit()
        self.db.refresh(class_obj)
        return class_obj

    def get_all_classes(self, tenant_id: UUID, division_id: Optional[int] = None) -> List[Class]:
        query = self.db.query(Class).filter(Class.tenant_id == tenant_id)
        if division_id:
            query = query.filter(Class.divisionId == division_id)
        return query.options(
            joinedload(Class.division).joinedload(Division.kingdom)
        ).order_by(Class.name.asc()).all()

    def get_class_by_id(self, class_id: int, tenant_id: UUID) -> Optional[Class]:
        return self.db.query(Class).filter(
            and_(Class.id == class_id, Class.tenant_id == tenant_id)
        ).options(
            joinedload(Class.division),
            selectinload(Class.orders)
        ).first()

    def update_class(self, class_id: int, data: dict, tenant_id: UUID) -> Optional[Class]:
        class_obj = self.db.query(Class).filter(
            and_(Class.id == class_id, Class.tenant_id == tenant_id)
        ).first()
        if class_obj:
            for key, value in data.items():
                setattr(class_obj, key, value)
            self.db.commit()
            self.db.refresh(class_obj)
        return class_obj

    def delete_class(self, class_id: int, tenant_id: UUID) -> bool:
        class_obj = self.db.query(Class).filter(
            and_(Class.id == class_id, Class.tenant_id == tenant_id)
        ).first()
        if class_obj:
            self.db.delete(class_obj)
            self.db.commit()
            return True
        return False

    def class_has_children(self, class_id: int, tenant_id: UUID) -> bool:
        count = self.db.query(Order).filter(
            and_(Order.classId == class_id, Order.tenant_id == tenant_id)
        ).count()
        return count > 0

    # Order operations
    def create_order(self, data: dict, tenant_id: UUID) -> Order:
        order = Order(**data, tenant_id=tenant_id)
        self.db.add(order)
        self.db.commit()
        self.db.refresh(order)
        return order

    def get_all_orders(self, tenant_id: UUID, class_id: Optional[int] = None) -> List[Order]:
        query = self.db.query(Order).filter(Order.tenant_id == tenant_id)
        if class_id:
            query = query.filter(Order.classId == class_id)
        return query.options(
            joinedload(Order.class_).joinedload(Class.division).joinedload(Division.kingdom)
        ).order_by(Order.name.asc()).all()

    def get_order_by_id(self, order_id: int, tenant_id: UUID) -> Optional[Order]:
        return self.db.query(Order).filter(
            and_(Order.id == order_id, Order.tenant_id == tenant_id)
        ).options(
            joinedload(Order.class_),
            selectinload(Order.families)
        ).first()

    def update_order(self, order_id: int, data: dict, tenant_id: UUID) -> Optional[Order]:
        order = self.db.query(Order).filter(
            and_(Order.id == order_id, Order.tenant_id == tenant_id)
        ).first()
        if order:
            for key, value in data.items():
                setattr(order, key, value)
            self.db.commit()
            self.db.refresh(order)
        return order

    def delete_order(self, order_id: int, tenant_id: UUID) -> bool:
        order = self.db.query(Order).filter(
            and_(Order.id == order_id, Order.tenant_id == tenant_id)
        ).first()
        if order:
            self.db.delete(order)
            self.db.commit()
            return True
        return False

    def order_has_children(self, order_id: int, tenant_id: UUID) -> bool:
        count = self.db.query(Family).filter(
            and_(Family.orderId == order_id, Family.tenant_id == tenant_id)
        ).count()
        return count > 0

    # Family operations
    def create_family(self, data: dict, tenant_id: UUID) -> Family:
        family = Family(**data, tenant_id=tenant_id)
        self.db.add(family)
        self.db.commit()
        self.db.refresh(family)
        return family

    def get_all_families(self, tenant_id: UUID, order_id: Optional[int] = None) -> List[Family]:
        query = self.db.query(Family).filter(Family.tenant_id == tenant_id)
        if order_id:
            query = query.filter(Family.orderId == order_id)
        return query.options(
            joinedload(Family.order).joinedload(Order.class_).joinedload(Class.division).joinedload(Division.kingdom)
        ).order_by(Family.name.asc()).all()

    def get_family_by_id(self, family_id: int, tenant_id: UUID) -> Optional[Family]:
        return self.db.query(Family).filter(
            and_(Family.id == family_id, Family.tenant_id == tenant_id)
        ).options(
            joinedload(Family.order),
            selectinload(Family.genera)
        ).first()

    def update_family(self, family_id: int, data: dict, tenant_id: UUID) -> Optional[Family]:
        family = self.db.query(Family).filter(
            and_(Family.id == family_id, Family.tenant_id == tenant_id)
        ).first()
        if family:
            for key, value in data.items():
                setattr(family, key, value)
            self.db.commit()
            self.db.refresh(family)
        return family

    def delete_family(self, family_id: int, tenant_id: UUID) -> bool:
        family = self.db.query(Family).filter(
            and_(Family.id == family_id, Family.tenant_id == tenant_id)
        ).first()
        if family:
            self.db.delete(family)
            self.db.commit()
            return True
        return False

    def family_has_children(self, family_id: int, tenant_id: UUID) -> bool:
        count = self.db.query(Genus).filter(
            and_(Genus.familyId == family_id, Genus.tenant_id == tenant_id)
        ).count()
        return count > 0

    # Genus operations
    def create_genus(self, data: dict, tenant_id: UUID) -> Genus:
        genus = Genus(**data, tenant_id=tenant_id)
        self.db.add(genus)
        self.db.commit()
        self.db.refresh(genus)
        return genus

    def get_all_genera(self, tenant_id: UUID, family_id: Optional[int] = None) -> List[Genus]:
        query = self.db.query(Genus).filter(Genus.tenant_id == tenant_id)
        if family_id:
            query = query.filter(Genus.familyId == family_id)
        return query.options(
            joinedload(Genus.family).joinedload(Family.order).joinedload(Order.class_).joinedload(Class.division).joinedload(Division.kingdom)
        ).order_by(Genus.name.asc()).all()

    def get_genus_by_id(self, genus_id: int, tenant_id: UUID) -> Optional[Genus]:
        return self.db.query(Genus).filter(
            and_(Genus.id == genus_id, Genus.tenant_id == tenant_id)
        ).options(
            joinedload(Genus.family)
        ).first()

    def update_genus(self, genus_id: int, data: dict, tenant_id: UUID) -> Optional[Genus]:
        genus = self.db.query(Genus).filter(
            and_(Genus.id == genus_id, Genus.tenant_id == tenant_id)
        ).first()
        if genus:
            for key, value in data.items():
                setattr(genus, key, value)
            self.db.commit()
            self.db.refresh(genus)
        return genus

    def delete_genus(self, genus_id: int, tenant_id: UUID) -> bool:
        genus = self.db.query(Genus).filter(
            and_(Genus.id == genus_id, Genus.tenant_id == tenant_id)
        ).first()
        if genus:
            self.db.delete(genus)
            self.db.commit()
            return True
        return False

    def genus_has_children(self, genus_id: int, tenant_id: UUID) -> bool:
        # For now, return False since PlantSpecies is not implemented
        return False

    # Taxonomy tree
    def get_taxonomy_tree(self, tenant_id: UUID) -> List[Kingdom]:
        return self.db.query(Kingdom).filter(
            Kingdom.tenant_id == tenant_id
        ).options(
            selectinload(Kingdom.divisions).selectinload(Division.classes).selectinload(Class.orders).selectinload(Order.families).selectinload(Family.genera)
        ).order_by(Kingdom.name.asc()).all()
