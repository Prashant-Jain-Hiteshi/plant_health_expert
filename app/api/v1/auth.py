import logging
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from app.database import get_db
from app.services.auth import AuthService
from app.schemas.user import SuperAdminRegister, LoginRequest, TokenResponse, UserResponse, AdminRegister
from app.utils.exceptions import UserAlreadyExistsException, InvalidCredentialsException
from app.api.deps import get_current_super_admin

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/super-admin/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register_super_admin(data: SuperAdminRegister, db: Session = Depends(get_db)):
    """
    Register a new Super Admin with comprehensive error handling and logging.
    Returns JWT token for immediate authentication.
    """
    logger.info(f"🔵 Registration attempt for email: {data.email}")
    
    try:
        # Validate email format
        if not data.email or "@" not in data.email:
            logger.warning(f"❌ Invalid email format: {data.email}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid email format"
            )
        
        # Validate password
        if not data.password or len(data.password) < 6:
            logger.warning(f"❌ Password too short for email: {data.email}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Password must be at least 6 characters long"
            )
        
        # Create auth service
        auth_service = AuthService(db)
        
        # Register super admin and get token
        token_response = auth_service.register_super_admin(data)
        
        logger.info(f"✅ Successfully registered super admin: {data.email} (ID: {token_response.user.id})")
        return token_response
        
    except UserAlreadyExistsException as e:
        logger.warning(f"⚠️  Registration failed - Email already exists: {data.email}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"User with email {data.email} already exists"
        )
    
    except IntegrityError as e:
        logger.error(f"❌ Database integrity error during registration: {str(e)}")
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already exists or database constraint violation"
        )
    
    except SQLAlchemyError as e:
        logger.error(f"❌ Database error during registration: {str(e)}", exc_info=True)
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database error occurred during registration"
        )
    
    except ValueError as e:
        logger.error(f"❌ Validation error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    
    except Exception as e:
        logger.error(f"❌ Unexpected error during registration for {data.email}: {str(e)}", exc_info=True)
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An unexpected error occurred: {str(e)}"
        )

@router.post("/login", response_model=TokenResponse)
def admin_login(data: LoginRequest, db: Session = Depends(get_db)):
    """
    Admin-only login. Returns JWT containing tenant_id for multi-tenant enforcement.
    """
    try:
        if not data.email or "@" not in data.email:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid email format")
        if not data.password:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Password is required")

        auth_service = AuthService(db)
        token_response = auth_service.login_admin(data)
        return token_response

    except InvalidCredentialsException as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(e))
    except SQLAlchemyError as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Database error occurred during admin login")
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"An unexpected error occurred: {str(e)}")

@router.post("/admin/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register_admin(
    data: AdminRegister,
    db: Session = Depends(get_db),
    _: None = Depends(get_current_super_admin),
):
    """
    Register an Admin user for a specific organization (by organization_id).
    Requires Super Admin authentication. Returns a JWT token for the new admin.
    """
    try:
        # Basic validations
        if not data.email or "@" not in data.email:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid email format")
        if not data.password or len(data.password) < 6:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Password must be at least 6 characters long")

        auth_service = AuthService(db)
        token_response = auth_service.register_admin(data)
        return token_response

    except UserAlreadyExistsException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except IntegrityError as e:
        db.rollback()
        logger.error(f"Integrity error during admin registration: {str(e)}")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already exists or invalid organization")
    except SQLAlchemyError as e:
        db.rollback()
        logger.error(f"Database error during admin registration: {str(e)}", exc_info=True)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Database error occurred during admin registration")
    except Exception as e:
        db.rollback()
        logger.error(f"Unexpected error during admin registration: {str(e)}", exc_info=True)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"An unexpected error occurred: {str(e)}")

@router.post("/login", response_model=TokenResponse)
def login(data: LoginRequest, db: Session = Depends(get_db)):
    """
    Login endpoint with comprehensive error handling and logging
    """
    logger.info(f"🔵 Login attempt for email: {data.email}")
    
    try:
        # Validate email format
        if not data.email or "@" not in data.email:
            logger.warning(f"❌ Invalid email format in login: {data.email}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid email format"
            )
        
        # Validate password
        if not data.password:
            logger.warning(f"❌ Empty password in login attempt: {data.email}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Password is required"
            )
        
        # Create auth service
        auth_service = AuthService(db)
        
        # Attempt login
        token_response = auth_service.login(data)
        
        logger.info(f"✅ Successful login for email: {data.email}")
        return token_response
        
    except InvalidCredentialsException as e:
        logger.warning(f"⚠️  Login failed - Invalid credentials for email: {data.email}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    except SQLAlchemyError as e:
        logger.error(f"❌ Database error during login: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database error occurred during login"
        )
    
    except Exception as e:
        logger.error(f"❌ Unexpected error during login for {data.email}: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An unexpected error occurred: {str(e)}"
        )
