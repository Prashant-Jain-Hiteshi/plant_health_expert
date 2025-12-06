from sqlalchemy import Column, String, Boolean, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid
import enum
from app.models.base import BaseModel

class UserRole(str, enum.Enum):
    SUPER_ADMIN = "super_admin"
    ADMIN = "admin"

class User(BaseModel):
    __tablename__ = "users"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    email = Column(String, unique=True, nullable=False, index=True)
    password_hash = Column(String, name="password", nullable=False)
    first_name = Column(String, name="firstName", nullable=True)
    last_name = Column(String, name="lastName", nullable=True)
    role = Column(
        SQLEnum(
            UserRole,
            name="userrole",
            values_callable=lambda e: [item.value for item in e],
        ),
        nullable=False,
        default=UserRole.ADMIN,
    )
    tenant_id = Column(UUID(as_uuid=True), nullable=True, index=True)
    is_active = Column(Boolean, name="isActive", default=True, nullable=False)
    
    # Alert relationships
    acknowledgedAlerts = relationship("GeneratedAlert", back_populates="acknowledgedByUser")
    
    @property
    def firstName(self):
        return self.first_name
    
    @property
    def lastName(self):
        return self.last_name
    
    @property
    def tenantId(self):
        return self.tenant_id
    
    @property
    def isActive(self):
        return self.is_active
    
    @property
    def createdAt(self):
        return self.created_at
