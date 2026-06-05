"""REST API endpoints for user authentication, profile, and admin management."""

from fastapi import APIRouter, HTTPException, status, Response, Depends
from pydantic import BaseModel, Field, EmailStr

from app.users.auth import get_password_hash, authenticate_user, create_access_token
from app.users.dao import UsersDAO
from app.users.dependicies import get_current_user, get_current_admin_user, get_current_active_user, require_roles
from app.users.models import User, Role
from app.users.schemas import (SendUserRegisterModel, SendUserAuthModel, UserAdminUpdateModel, UserMefUpdateModel, UserResponseModel)

router = APIRouter(prefix="/auth", tags=["Auth"])



@router.post("/register/")
async def register_user(user_data: SendUserRegisterModel) -> dict[str, str] | None:
    """Register a new user.
    
    Args:
        user_data: User registration data
        
    Returns:
        dict[str, str]: Success message.
        
    Raises:
        HTTPException: 409 if user already exists.
    """
    user = await UsersDAO.find_one_or_none_by_filter(email=user_data.email)

    if user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User is already exists"
        )
    user_dict = user_data.model_dump(exclude={'password_confirm'})
    user_dict["password"] = get_password_hash(user_data.password)
    await UsersDAO.add(**user_dict)
    return {"message": "Registration successfully"}



@router.post("/login/")
async def login_user(response: Response, user_data: SendUserAuthModel) -> dict | None:
    """Authenticate user and create JWT token.
    
    Sets HTTP-only ``users_access_token`` cookie on success.
    
    Args:
        response: FastAPI Response object for setting cookies.
        user_data: User authentication data.
        
    Returns:
        dict: Authentication response with access token.
        
    Raises:
        HTTPException: 401 if authentication fails.
    """
    check = await authenticate_user(email=user_data.email, password=user_data.password)

    if check is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Password or login is not right"
        )

    access_token = create_access_token({"sub": str(check.id)})
    response.set_cookie(key="users_access_token", value=access_token, httponly=True)
    return {"ok": True, "access_token": access_token, "refresh_token": None, "message": "Authorisation successful"}



@router.get("/me/",  summary="GET current user profile - for logged user only", response_model=UserResponseModel)
async def get_me(user_data: User = Depends(get_current_active_user)):
    """Get current user profile.
    
    Args:
        user_data: Current authenticated user
        
    Returns:
        UserResponseModel: User profile data
    """
    return user_data



@router.patch("/me/update")
async def update_me(
    user_update: UserMefUpdateModel, 
    current_user: User = Depends(get_current_active_user)
) -> dict[str, str]:
    """Update current user's profile (name, email, password).
    
    Args:
        user_update: Fields to update (partial).
        current_user: Authenticated active user.
        
    Returns:
        dict[str, str]: Success message.
        
    Raises:
        HTTPException: 400 if no fields provided, 409 if email already exists,
            500 if update fails.
    """
    update_data = user_update.model_dump(exclude_none=True)
    
    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No data provided for update"
        )
    
    # Check email uniqueness if email is being updated
    if "email" in update_data and update_data["email"] != current_user.email:
        duplicate_user = await UsersDAO.find_one_or_none_by_filter(email=update_data["email"])
        if duplicate_user:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email already exists"
            )
    
    # Hash password if provided
    if "password" in update_data and update_data["password"]:
        update_data["password"] = get_password_hash(update_data["password"])
    
    try:
        updated_rows = await UsersDAO.update(
            filter_by={"id": current_user.id},
            **update_data
        )
        
        if updated_rows == 0:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to update user"
            )
        
        return {"message": "User updated successfully"}
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error updating user: {str(e)}"
        )


@router.post("/logout/",  summary="LOGOUT - for current active users")
async def logout_user(
    response: Response,
    current_user: User = Depends(get_current_active_user)
) -> dict[str, str]:
    """Log out the current user by clearing the access token cookie.
    
    Args:
        response: FastAPI Response object for deleting cookies.
        current_user: Authenticated active user.
        
    Returns:
        dict[str, str]: Success message.
    """
    response.delete_cookie(key="users_access_token")
    return {"message": "User is logout"}



@router.get("/all_users/",  summary="GET all users - for admin only", response_model=list[UserResponseModel])
async def get_all_users(user_data: User = Depends(require_roles(Role.admin))):
    """Return all registered users (admin only).
    
    Args:
        user_data: Authenticated admin user.
        
    Returns:
        list[UserResponseModel]: All users in the database.
    """
    return await UsersDAO.find_all()


@router.put("/update_user/{user_id}",  summary="UPDATE full user - for admin only")
async def update_user(
    user_id: int, 
    user_update: UserAdminUpdateModel,
    current_admin: User = Depends(require_roles(Role.admin))
) -> dict[str, str]:
    """Update any user field including role and active status (admin only).
    
    Args:
        user_id: Target user primary key.
        user_update: Fields to update (partial).
        current_admin: Authenticated admin user.
        
    Returns:
        dict[str, str]: Success message.
        
    Raises:
        HTTPException: 404 if user not found, 409 if email already exists,
            500 if update fails.
    """
    existing_user = await UsersDAO.find_one_or_none_by_id(user_id)
    if not existing_user:
        raise HTTPException(status_code=404, detail="User not found")

    update_data = user_update.model_dump(exclude_none=True, exclude={'id'})

    if "password" in update_data and update_data["password"]:
        update_data["password"] = get_password_hash(update_data["password"])

    if "email" in update_data and update_data["email"] != existing_user.email:
        duplicate_user = await UsersDAO.find_one_or_none_by_filter(email=update_data["email"])
        if duplicate_user:
            raise HTTPException(status_code=409, detail="Email already exists")

    updated_rows = await UsersDAO.update(
        filter_by={"id": user_id},
        **update_data
    )

    if updated_rows == 0:
        raise HTTPException(status_code=500, detail="Failed to update user")

    return {"message": f"User {user_id} updated successfully!"}



@router.patch("/me/delete",  summary="DELETE lite user - for current logged-in user only")
async def deactivate_current_user(current_user: User = Depends(get_current_active_user)) -> dict[str, str]:
    """Soft-delete the current user by setting ``is_active`` to False.
    
    Args:
        current_user: Authenticated active user.
        
    Returns:
        dict[str, str]: Success message.
        
    Raises:
        HTTPException: 500 if deactivation fails.
    """
    try:
        updated_rows = await UsersDAO.update(
            filter_by={"id": current_user.id},
            is_active=False
        )

        if updated_rows == 0:
            raise HTTPException(
                status_code=500,
                detail="Failed to deactivate user"
            )

        return {"message": "User deactivated successfully"}

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error deactivating user: {str(e)}"
        )


@router.delete("auth/delete/{user_id}",
               summary="DELETE user - for admin only")
async def delete_user(user_id: int, current_admin: User = Depends(require_roles(Role.admin))) -> dict[str, str]:
    """Permanently delete a user by ID (admin only).
    
    Args:
        user_id: Target user primary key.
        current_admin: Authenticated admin user.
        
    Returns:
        dict[str, str]: Success message.
        
    Raises:
        HTTPException: 404 if user not found, 400 if admin tries to delete
            own account, 500 if delete fails.
    """
    existing_user = await UsersDAO.find_one_or_none_by_id(user_id)
    if not existing_user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    if current_admin.id == user_id:
        raise HTTPException(
            status_code=400,
            detail="Cannot delete your own account"
        )

    try:
        deleted_rows = await UsersDAO.delete(id=user_id)

        if deleted_rows == 0:
            raise HTTPException(
                status_code=500,
                detail="Failed to delete user"
            )

        return {"message": f"User {user_id} deleted successfully"}

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error deleting user: {str(e)}"
        )