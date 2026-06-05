"""Pydantic schemas for user registration, authentication, and profile updates."""

from pydantic import BaseModel, EmailStr, Field, model_validator

from app.users.models import Role


class SendUserRegisterModel(BaseModel):
    """Schema for user registration request."""

    name: str = Field(..., min_length=2, max_length=50, description="Name, from 2 to 50 symbols")
    email: EmailStr = Field(..., description="Email")
    password: str = Field(..., min_length=6, max_length=50, description="Password, from 6 to 50 symbols")
    password_confirm: str = Field(..., min_length=6, max_length=50, description="Password confirmation")

    @model_validator(mode='after')
    def passwords_match(self):
        """Validate that password and password_confirm match.
        
        Raises:
            ValueError: If passwords do not match.
        """
        if self.password != self.password_confirm:
            raise ValueError('Passwords do not match')
        return self



class SendUserAuthModel(BaseModel):
    """Schema for user authentication request."""
    email: EmailStr = Field(..., description="Email")
    password: str = Field(..., min_length=5, max_length=50, description="Password, from 5 to 50 symbols")



class UserAdminUpdateModel(BaseModel):
    """Schema for admin user update request."""
    name: str | None = Field(None, min_length=2, max_length=50, description="Name, from 2 to 50 symbols")
    email: EmailStr | None = Field(None, description="Email")
    password: str | None = Field(None, min_length=6, max_length=50, description="Password, from 6 to 50 symbols")
    role: Role | None = Field(None, description="User role")
    is_active: bool | None = Field(None, description="User active status")


class UserMefUpdateModel(BaseModel):
    """Schema for user self-update request."""
    name: str | None = Field(None, min_length=2, max_length=50, description="Name, from 2 to 50 symbols")
    email: EmailStr | None = Field(None, description="Email")
    password: str | None = Field(None, min_length=6, max_length=50, description="Password, from 6 to 50 symbols")


class UserResponseModel(BaseModel):
    """User response model without password for security."""
    id: int
    name: str
    email: str
    role: Role
    is_active: bool

    model_config = {"from_attributes": True}
