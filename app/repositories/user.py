from sqlalchemy.orm import Session
from sqlalchemy.exc import ProgrammingError
from typing import Optional
from uuid import UUID
from app.models.user import User, UserRole

class UserRepository:
    def __init__(self, db: Session):
        self.db = db
    
    def get_by_email(self, email: str) -> Optional[User]:
        try:
            return self.db.query(User).filter(User.email == email).first()
        except ProgrammingError as e:
            # Auto-sync schema if a new column is missing, then retry once
            if "UndefinedColumn" in str(e):
                try:
                    from app.database import sync_schema
                    sync_schema()
                    return self.db.query(User).filter(User.email == email).first()
                except Exception:
                    pass
            raise Exception(f"Error fetching user by email: {str(e)}")
        except Exception as e:
            raise Exception(f"Error fetching user by email: {str(e)}")
    
    def get_by_id(self, user_id: UUID) -> Optional[User]:
        try:
            return self.db.query(User).filter(User.id == user_id).first()
        except ProgrammingError as e:
            if "UndefinedColumn" in str(e):
                try:
                    from app.database import sync_schema
                    sync_schema()
                    return self.db.query(User).filter(User.id == user_id).first()
                except Exception:
                    pass
            raise Exception(f"Error fetching user by ID: {str(e)}")
        except Exception as e:
            raise Exception(f"Error fetching user by ID: {str(e)}")
    
    def create(self, email: str, password_hash: str, role: UserRole, tenant_id: Optional[UUID] = None, 
               first_name: Optional[str] = None, last_name: Optional[str] = None) -> User:
        try:
            # Ensure DB receives the enum's value ('super_admin'|'admin')
            if isinstance(role, UserRole):
                role_value = role.value
            elif isinstance(role, str):
                # Allow passing enum name like 'SUPER_ADMIN' or correct value 'super_admin'
                try:
                    role_value = UserRole[role].value  # enum name -> value
                except KeyError:
                    role_value = role.lower()
            else:
                role_value = str(role).lower()
            user = User(
                email=email,
                password_hash=password_hash,
                role=role_value,
                tenant_id=tenant_id,
                first_name=first_name,
                last_name=last_name,
                is_active=True
            )
            self.db.add(user)
            self.db.commit()
            self.db.refresh(user)
            return user
        except Exception as e:
            self.db.rollback()
            raise Exception(f"Error creating user: {str(e)}")
    
    def get_all_by_role(self, role: UserRole) -> list[User]:
        try:
            return self.db.query(User).filter(User.role == role).all()
        except Exception as e:
            raise Exception(f"Error fetching users by role: {str(e)}")
    
    def get_by_tenant_id(self, tenant_id: UUID) -> list[User]:
        try:
            return self.db.query(User).filter(User.tenant_id == tenant_id).all()
        except Exception as e:
            raise Exception(f"Error fetching users by tenant: {str(e)}")
