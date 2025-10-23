import logging
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from app.database import get_db
from app.api.deps import get_current_admin
from app.models.user import User
from app.services.taxonomy import TaxonomyService
from app.schemas.taxonomy import (
    KingdomCreate, KingdomUpdate, KingdomResponse,
    DivisionCreate, DivisionUpdate, DivisionResponse,
    ClassCreate, ClassUpdate, ClassResponse,
    OrderCreate, OrderUpdate, OrderResponse,
    FamilyCreate, FamilyUpdate, FamilyResponse,
    GenusCreate, GenusUpdate, GenusResponse
)
from app.utils.exceptions import (
    TaxonomyNotFoundException,
    TaxonomyValidationException,
    TaxonomyHasChildrenException
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/taxonomy", tags=["Taxonomy"])

# Kingdom endpoints
@router.post("/kingdoms", response_model=KingdomResponse, status_code=status.HTTP_201_CREATED)
def create_kingdom(
    data: KingdomCreate,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Create kingdom"""
    try:
        service = TaxonomyService(db)
        return service.create_kingdom(data, current_user.tenant_id)
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error creating kingdom: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to create kingdom")

@router.get("/kingdoms", response_model=List[KingdomResponse])
def find_all_kingdoms(
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get all kingdoms"""
    try:
        service = TaxonomyService(db)
        return service.find_all_kingdoms(current_user.tenant_id)
    except Exception as e:
        logger.error(f"❌ Error fetching kingdoms: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch kingdoms")

@router.get("/kingdoms/{id}", response_model=KingdomResponse)
def find_one_kingdom(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get kingdom by ID"""
    try:
        service = TaxonomyService(db)
        return service.find_one_kingdom(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error fetching kingdom {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch kingdom")

@router.put("/kingdoms/{id}", response_model=KingdomResponse)
def update_kingdom(
    id: int,
    data: KingdomUpdate,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Update kingdom"""
    try:
        service = TaxonomyService(db)
        return service.update_kingdom(id, data, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error updating kingdom {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update kingdom")

@router.delete("/kingdoms/{id}")
def remove_kingdom(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Delete kingdom"""
    try:
        service = TaxonomyService(db)
        return service.remove_kingdom(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyHasChildrenException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error deleting kingdom {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to delete kingdom")

# Division endpoints
@router.post("/divisions", response_model=DivisionResponse, status_code=status.HTTP_201_CREATED)
def create_division(
    data: DivisionCreate,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Create division"""
    try:
        service = TaxonomyService(db)
        return service.create_division(data, current_user.tenant_id)
    except TaxonomyValidationException as e:
        logger.error(f"❌ Validation error creating division: {str(e)}")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error creating division: {str(e)}")
        import traceback
        logger.error(f"❌ Full traceback: {traceback.format_exc()}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to create division: {str(e)}")

@router.get("/divisions", response_model=List[DivisionResponse])
def find_all_divisions(
    kingdomId: Optional[int] = Query(None),
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get all divisions"""
    try:
        service = TaxonomyService(db)
        return service.find_all_divisions(current_user.tenant_id, kingdomId)
    except Exception as e:
        logger.error(f"❌ Error fetching divisions: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch divisions")

@router.get("/divisions/{id}", response_model=DivisionResponse)
def find_one_division(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get division by ID"""
    try:
        service = TaxonomyService(db)
        return service.find_one_division(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error fetching division {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch division")

@router.put("/divisions/{id}", response_model=DivisionResponse)
def update_division(
    id: int,
    data: DivisionUpdate,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Update division"""
    try:
        service = TaxonomyService(db)
        return service.update_division(id, data, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error updating division {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update division")

@router.delete("/divisions/{id}")
def remove_division(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Delete division"""
    try:
        service = TaxonomyService(db)
        return service.remove_division(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyHasChildrenException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error deleting division {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to delete division")

# Class endpoints
@router.post("/classes", response_model=ClassResponse, status_code=status.HTTP_201_CREATED)
def create_class(
    data: ClassCreate,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Create class"""
    try:
        service = TaxonomyService(db)
        return service.create_class(data, current_user.tenant_id)
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error creating class: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to create class")

@router.get("/classes", response_model=List[ClassResponse])
def find_all_classes(
    divisionId: Optional[int] = Query(None),
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get all classes"""
    try:
        service = TaxonomyService(db)
        return service.find_all_classes(current_user.tenant_id, divisionId)
    except Exception as e:
        logger.error(f"❌ Error fetching classes: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch classes")

@router.get("/classes/{id}", response_model=ClassResponse)
def find_one_class(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get class by ID"""
    try:
        service = TaxonomyService(db)
        return service.find_one_class(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error fetching class {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch class")

@router.put("/classes/{id}", response_model=ClassResponse)
def update_class(
    id: int,
    data: ClassUpdate,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Update class"""
    try:
        service = TaxonomyService(db)
        return service.update_class(id, data, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error updating class {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update class")

@router.delete("/classes/{id}")
def remove_class(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Delete class"""
    try:
        service = TaxonomyService(db)
        return service.remove_class(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyHasChildrenException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error deleting class {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to delete class")

# Order endpoints
@router.post("/orders", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
def create_order(
    data: OrderCreate,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Create order"""
    try:
        service = TaxonomyService(db)
        return service.create_order(data, current_user.tenant_id)
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error creating order: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to create order")

@router.get("/orders", response_model=List[OrderResponse])
def find_all_orders(
    classId: Optional[int] = Query(None),
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get all orders"""
    try:
        service = TaxonomyService(db)
        return service.find_all_orders(current_user.tenant_id, classId)
    except Exception as e:
        logger.error(f"❌ Error fetching orders: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch orders")

@router.get("/orders/{id}", response_model=OrderResponse)
def find_one_order(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get order by ID"""
    try:
        service = TaxonomyService(db)
        return service.find_one_order(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error fetching order {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch order")

@router.put("/orders/{id}", response_model=OrderResponse)
def update_order(
    id: int,
    data: OrderUpdate,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Update order"""
    try:
        service = TaxonomyService(db)
        return service.update_order(id, data, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error updating order {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update order")

@router.delete("/orders/{id}")
def remove_order(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Delete order"""
    try:
        service = TaxonomyService(db)
        return service.remove_order(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyHasChildrenException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error deleting order {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to delete order")

# Family endpoints
@router.post("/families", response_model=FamilyResponse, status_code=status.HTTP_201_CREATED)
def create_family(
    data: FamilyCreate,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Create family"""
    try:
        service = TaxonomyService(db)
        return service.create_family(data, current_user.tenant_id)
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error creating family: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to create family")

@router.get("/families", response_model=List[FamilyResponse])
def find_all_families(
    orderId: Optional[int] = Query(None),
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get all families"""
    try:
        service = TaxonomyService(db)
        return service.find_all_families(current_user.tenant_id, orderId)
    except Exception as e:
        logger.error(f"❌ Error fetching families: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch families")

@router.get("/families/{id}", response_model=FamilyResponse)
def find_one_family(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get family by ID"""
    try:
        service = TaxonomyService(db)
        return service.find_one_family(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error fetching family {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch family")

@router.put("/families/{id}", response_model=FamilyResponse)
def update_family(
    id: int,
    data: FamilyUpdate,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Update family"""
    try:
        service = TaxonomyService(db)
        return service.update_family(id, data, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error updating family {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update family")

@router.delete("/families/{id}")
def remove_family(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Delete family"""
    try:
        service = TaxonomyService(db)
        return service.remove_family(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyHasChildrenException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error deleting family {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to delete family")

# Genus endpoints
@router.post("/genera", response_model=GenusResponse, status_code=status.HTTP_201_CREATED)
def create_genus(
    data: GenusCreate,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Create genus"""
    try:
        service = TaxonomyService(db)
        return service.create_genus(data, current_user.tenant_id)
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error creating genus: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to create genus")

@router.get("/genera", response_model=List[GenusResponse])
def find_all_genera(
    familyId: Optional[int] = Query(None),
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get all genera"""
    try:
        service = TaxonomyService(db)
        return service.find_all_genera(current_user.tenant_id, familyId)
    except Exception as e:
        logger.error(f"❌ Error fetching genera: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch genera")

@router.get("/genera/{id}", response_model=GenusResponse)
def find_one_genus(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get genus by ID"""
    try:
        service = TaxonomyService(db)
        return service.find_one_genus(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error fetching genus {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch genus")

@router.put("/genera/{id}", response_model=GenusResponse)
def update_genus(
    id: int,
    data: GenusUpdate,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Update genus"""
    try:
        service = TaxonomyService(db)
        return service.update_genus(id, data, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except TaxonomyValidationException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error updating genus {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update genus")

@router.delete("/genera/{id}")
def remove_genus(
    id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Delete genus"""
    try:
        service = TaxonomyService(db)
        return service.remove_genus(id, current_user.tenant_id)
    except TaxonomyNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error deleting genus {id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to delete genus")

# Get full taxonomy tree
@router.get("/tree", response_model=List[KingdomResponse])
def get_taxonomy_tree(
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get full taxonomy tree"""
    try:
        service = TaxonomyService(db)
        return service.get_taxonomy_tree(current_user.tenant_id)
    except Exception as e:
        logger.error(f"❌ Error fetching taxonomy tree: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch taxonomy tree")
