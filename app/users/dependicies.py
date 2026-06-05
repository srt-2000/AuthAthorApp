"""FastAPI dependencies for JWT authentication and role-based authorization."""

from datetime import datetime, timezone

from fastapi import HTTPException, Request, status, Depends
import jwt
from jwt.exceptions import DecodeError, ExpiredSignatureError

from app.config import get_auth_data
from app.users.dao import UsersDAO
from app.users.models import User, Role


def get_token(request: Request):
    """Extract JWT token from HTTP-only cookie.
    
    Args:
        request: FastAPI Request object
        
    Returns:
        str: JWT token from cookie
        
    Raises:
        HTTPException: 401 if token not found
    """
    token = request.cookies.get("users_access_token")
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token is not found"
        )
    return token


async def get_current_user(token: str = Depends(get_token)):
    """Validate JWT token and return authenticated user.
    
    Args:
        token: JWT token from cookie
        
    Returns:
        User: Authenticated user object
        
    Raises:
        HTTPException: 401 if token is invalid, missing or expired ``exp`` claim,
            ``sub`` claim is missing, or user is not found
    """
    try:
        auth_data = get_auth_data()
        payload = jwt.decode(
            token,
            auth_data["secret_key"],
            algorithms=[auth_data["algorithm"]]
        )
    except (DecodeError, ExpiredSignatureError, Exception):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token is not valid"
        )

    expire: str | None = payload.get("exp")
    if not expire:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token is expired"
        )

    expire_to_float: float = float(expire)
    expire_time = datetime.fromtimestamp(expire_to_float, tz=timezone.utc)

    if expire_time < datetime.now(timezone.utc):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token is expired"
        )

    user_id: str | None = payload.get("sub")

    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="ID is not found"
        )

    user = await UsersDAO.find_one_or_none_by_id(int(user_id))

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found"
        )

    return user



async def get_current_admin_user(current_user: User = Depends(get_current_user)):
    """Ensure current user has admin role.
    
    Args:
        current_user: Authenticated user from get_current_user
        
    Returns:
        User: Admin user
        
    Raises:
        HTTPException: 403 if user is not admin
    """
    if current_user.role == Role.admin:
        return current_user
    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You have to be admin")



async def get_current_manager_user(current_user: User = Depends(get_current_user)):
    """Ensure current user has manager role.
    
    Args:
        current_user: Authenticated user from get_current_user
        
    Returns:
        User: Manager user
        
    Raises:
        HTTPException: 403 if user is not manager
    """
    if current_user.role == Role.manager:
        return current_user
    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You have to be manager")


async def get_current_active_user(current_user: User = Depends(get_current_user)) -> User:
    """Ensure current user is authenticated and active (is_active=True).
    
    Used for endpoints where role checking is not required.
    
    Args:
        current_user: Authenticated user from get_current_user
        
    Returns:
        User: Active user
        
    Raises:
        HTTPException: 403 if user is not active
    """
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User is not active"
        )
    return current_user


def require_roles(*allowed_roles: Role):
    """Factory dependency for user role checking.
    
    Automatically checks is_active and required role.
    
    Usage:
        @router.post("/create")
        async def create(user: User = Depends(require_roles(Role.manager, Role.admin))):
            ...
    
    Args:
        *allowed_roles: Roles that are allowed to access the endpoint
        
    Returns:
        Callable: Dependency function that validates user role
    """
    async def role_checker(current_user: User = Depends(get_current_user)) -> User:
        if not current_user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User is not active"
            )
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions"
            )
        return current_user
    return role_checker