"""Password hashing, JWT token creation, and user authentication utilities."""

from fastapi import HTTPException, status
import jwt
from datetime import timedelta, datetime, timezone
from passlib.context import CryptContext
from pydantic import EmailStr
from app.config import get_auth_data
from app.users.dao import UsersDAO

pwd_context = CryptContext(schemes=["bcrypt"],deprecated="auto")


def get_password_hash(password: str) -> str:
    """Hash password using bcrypt.
    
    Args:
        password: Plain text password
        
    Returns:
        str: Hashed password
    """
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify password against hash.
    
    Args:
        plain_password: Plain text password
        hashed_password: Hashed password from database
        
    Returns:
        bool: True if password matches, False otherwise
    """
    return pwd_context.verify(plain_password, hashed_password)

def create_access_token(data: dict) -> str:
    """Create JWT access token with a 30-day expiration claim.
    
    Args:
        data: Dictionary containing user data (typically ``{"sub": user_id}``).
            Adds ``exp`` claim (30 days from now, UTC) automatically.
        
    Returns:
        str: Encoded JWT token.
    """
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(days=30)
    to_encode.update({"exp": expire})
    auth_data = get_auth_data()
    encode_jwt = jwt.encode(to_encode, auth_data["secret_key"], algorithm=auth_data["algorithm"])
    return encode_jwt


async def authenticate_user(email: EmailStr, password: str):
    """Authenticate user with email and password.
    
    Args:
        email: User email address
        password: Plain text password
        
    Returns:
        User: Authenticated user object or None if authentication fails
        
    Raises:
        HTTPException: 401 if user is not active
    """
    user = await UsersDAO.find_one_or_none_by_filter(email=email)
    if not user or verify_password(plain_password=password, hashed_password=user.password) is False:
        return None
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User is not active"
        )
    return user


