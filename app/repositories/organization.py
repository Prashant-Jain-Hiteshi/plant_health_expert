from sqlalchemy.orm import Session
from typing import Optional
from uuid import UUID
from app.models.organization import Organization

class OrganizationRepository:
    def __init__(self, db: Session):
        self.db = db
    
    def get_by_id(self, org_id: UUID) -> Optional[Organization]:
        try:
            return self.db.query(Organization).filter(Organization.id == org_id).first()
        except Exception as e:
            raise Exception(f"Error fetching organization by ID: {str(e)}")
    
    def get_by_tenant_id(self, tenant_id: UUID) -> Optional[Organization]:
        try:
            return self.db.query(Organization).filter(Organization.tenant_id == tenant_id).first()
        except Exception as e:
            raise Exception(f"Error fetching organization by tenant ID: {str(e)}")
    
    def get_by_email(self, email: str) -> Optional[Organization]:
        try:
            return self.db.query(Organization).filter(Organization.contact_email == email).first()
        except Exception as e:
            raise Exception(f"Error fetching organization by email: {str(e)}")
    
    def create(self, name: str, created_by_id: UUID, contact_email: Optional[str] = None, 
               phone: Optional[str] = None, address: Optional[str] = None) -> Organization:
        try:
            organization = Organization(
                name=name,
                created_by=created_by_id,
                contact_email=contact_email,
                phone=phone,
                address=address,
                is_active=True
            )
            self.db.add(organization)
            self.db.commit()
            self.db.refresh(organization)
            return organization
        except Exception as e:
            self.db.rollback()
            raise Exception(f"Error creating organization: {str(e)}")
    
    def get_all(self) -> list[Organization]:
        try:
            return self.db.query(Organization).all()
        except Exception as e:
            raise Exception(f"Error fetching all organizations: {str(e)}")
