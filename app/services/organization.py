import logging
from sqlalchemy.orm import Session
from app.repositories.organization import OrganizationRepository
from app.schemas.organization import OrganizationCreate, OrganizationResponse
from app.models.user import User

logger = logging.getLogger(__name__)

class OrganizationService:
    def __init__(self, db: Session):
        self.db = db
        self.org_repo = OrganizationRepository(db)
    
    def create_organization(self, data: OrganizationCreate, created_by: User) -> OrganizationResponse:
        """
        Create a new organization with auto-generated tenant_id.
        Only Super Admin can create organizations.
        """
        try:
            # Check if organization email already exists
            if data.contact_email:
                existing_org = self.org_repo.get_by_email(data.contact_email)
                if existing_org:
                    raise ValueError(f"Organization with email {data.contact_email} already exists")
            
            # Create organization (tenant_id is auto-generated in model)
            organization = self.org_repo.create(
                name=data.name,
                contact_email=data.contact_email,
                phone=data.phone,
                address=data.address,
                created_by_id=created_by.id
            )
            
            logger.info(f"Organization created: {organization.name} (ID: {organization.id}, Tenant: {organization.tenant_id})")
            
            return OrganizationResponse.from_orm(organization)
            
        except ValueError:
            raise
        except Exception as e:
            logger.error(f"Error creating organization: {str(e)}")
            raise Exception(f"Failed to create organization: {str(e)}")
