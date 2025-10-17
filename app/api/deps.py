import logging
from typing import Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from app.database import get_db
from app.utils.security import decode_access_token
from app.repositories.user import UserRepository
from app.models.user import User, UserRole

# Configure logging
logger = logging.getLogger(__name__)

# Security scheme for Bearer token
security = HTTPBearer()

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    """
    Dependency to get the current authenticated user from JWT token.
    Validates token and returns User object.
    """
    token = credentials.credentials
    
    # Decode JWT token
    payload = decode_access_token(token)
    if not payload:
        logger.warning("❌ Invalid or expired token")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Extract user_id from token
    user_id: str = payload.get("user_id")
    if not user_id:
        logger.warning("❌ Token missing user_id")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Fetch user from database
    user_repo = UserRepository(db)
    try:
        from uuid import UUID
        user = user_repo.get_by_id(UUID(user_id))
    except Exception as e:
        logger.error(f"❌ Error fetching user: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not user:
        logger.warning(f"❌ User not found for ID: {user_id}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Check if user is active
    if not user.is_active:
        logger.warning(f"❌ Inactive user attempted access: {user.email}")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive"
        )
    
    logger.info(f"✅ Authenticated user: {user.email} (Role: {user.role.value})")
    return user


def get_current_super_admin(
    current_user: User = Depends(get_current_user)
) -> User:
    """
    Dependency to ensure the current user is a Super Admin.
    Use this to protect Super Admin-only routes.
    """
    if current_user.role != UserRole.SUPER_ADMIN:
        logger.warning(f"⚠️  Access denied - User {current_user.email} is not a Super Admin")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied. Super Admin privileges required."
        )
    
    logger.info(f"✅ Super Admin access granted: {current_user.email}")
    return current_user


def get_current_admin(
    current_user: User = Depends(get_current_user)
) -> User:
    """
    Dependency to ensure the current user is an Admin.
    Use this to protect Admin-only routes.
    """
    if current_user.role != UserRole.ADMIN:
        logger.warning(f"⚠️  Access denied - User {current_user.email} is not an Admin")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied. Admin privileges required."
        )
    
    logger.info(f"✅ Admin access granted: {current_user.email}")
    return current_user


def get_current_active_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """
    Dependency to get current active user (any role).
    Use this for routes accessible to all authenticated users.
    """
    return current_user
