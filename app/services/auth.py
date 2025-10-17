from sqlalchemy.orm import Session
from app.repositories.user import UserRepository
from app.repositories.organization import OrganizationRepository
from app.models.user import UserRole
from app.utils.security import hash_password, verify_password, create_access_token
from app.utils.exceptions import UserAlreadyExistsException, InvalidCredentialsException
from app.schemas.user import SuperAdminRegister, LoginRequest, TokenResponse, UserResponse, AdminRegister

class AuthService:
    def __init__(self, db: Session):
        self.db = db
        self.user_repo = UserRepository(db)
        self.org_repo = OrganizationRepository(db)
    
    def register_super_admin(self, data: SuperAdminRegister) -> TokenResponse:
        try:
            existing_user = self.user_repo.get_by_email(data.email)
            if existing_user:
                raise UserAlreadyExistsException("User with this email already exists")
            
            password_hash = hash_password(data.password)
            
            user = self.user_repo.create(
                email=data.email,
                password_hash=password_hash,
                role=UserRole.SUPER_ADMIN,
                tenant_id=None
            )
            
            # Generate JWT token for the newly registered super admin
            token_data = {
                "user_id": str(user.id),
                "email": user.email,
                "role": user.role.value,
                "tenant_id": str(user.tenant_id) if user.tenant_id else None
            }
            
            access_token = create_access_token(token_data)
            
            return TokenResponse(
                accessToken=access_token,
                user=UserResponse.from_orm(user)
            )
        except UserAlreadyExistsException:
            raise
        except Exception as e:
            raise Exception(f"Error registering super admin: {str(e)}")
    
    def login(self, data: LoginRequest) -> TokenResponse:
        try:
            user = self.user_repo.get_by_email(data.email)
            if not user:
                raise InvalidCredentialsException("Invalid email or password")
            
            if not verify_password(data.password, user.password_hash):
                raise InvalidCredentialsException("Invalid email or password")
            
            if not user.is_active:
                raise InvalidCredentialsException("User account is inactive")
            
            token_data = {
                "user_id": str(user.id),
                "email": user.email,
                "role": user.role.value,
                "tenant_id": str(user.tenant_id) if user.tenant_id else None
            }
            
            access_token = create_access_token(token_data)
            
            return TokenResponse(
                accessToken=access_token,
                user=UserResponse.from_orm(user)
            )
        except InvalidCredentialsException:
            raise
        except Exception as e:
            raise Exception(f"Error during login: {str(e)}")

    def login_admin(self, data: LoginRequest) -> TokenResponse:
        """
        Authenticate an Admin user only. Ensures role == ADMIN and user is active.
        Returns TokenResponse containing tenant_id in the JWT payload.
        """
        try:
            user = self.user_repo.get_by_email(data.email)
            if not user:
                raise InvalidCredentialsException("Invalid email or password")

            if user.role != UserRole.ADMIN:
                raise InvalidCredentialsException("User is not an admin")

            if not verify_password(data.password, user.password_hash):
                raise InvalidCredentialsException("Invalid email or password")

            if not user.is_active:
                raise InvalidCredentialsException("User account is inactive")

            token_data = {
                "user_id": str(user.id),
                "email": user.email,
                "role": user.role.value,
                "tenant_id": str(user.tenant_id) if user.tenant_id else None,
            }

            access_token = create_access_token(token_data)

            return TokenResponse(
                accessToken=access_token,
                user=UserResponse.from_orm(user),
            )
        except InvalidCredentialsException:
            raise
        except Exception as e:
            raise Exception(f"Error during admin login: {str(e)}")

    def register_admin(self, data: AdminRegister) -> TokenResponse:
        """
        Register an Admin user linked to a given organization. Requires that:
        - Email is unique
        - Organization exists
        - Admin's tenant_id is set to organization's tenant_id
        Returns a TokenResponse for immediate authentication.
        """
        try:
            # Email uniqueness
            existing_user = self.user_repo.get_by_email(data.email)
            if existing_user:
                raise UserAlreadyExistsException("User with this email already exists")

            # Organization existence
            org = self.org_repo.get_by_id(data.organizationId)
            if not org:
                raise ValueError("Organization not found")

            # Create admin user with org tenant
            password_hash = hash_password(data.password)
            user = self.user_repo.create(
                email=data.email,
                password_hash=password_hash,
                role=UserRole.ADMIN,
                tenant_id=org.tenant_id,
                first_name=data.firstName,
                last_name=data.lastName,
            )

            token_data = {
                "user_id": str(user.id),
                "email": user.email,
                "role": user.role.value,
                "tenant_id": str(user.tenant_id) if user.tenant_id else None,
            }
            access_token = create_access_token(token_data)

            return TokenResponse(
                accessToken=access_token,
                user=UserResponse.from_orm(user),
            )
        except UserAlreadyExistsException:
            raise
        except ValueError:
            raise
        except Exception as e:
            raise Exception(f"Error registering admin: {str(e)}")
