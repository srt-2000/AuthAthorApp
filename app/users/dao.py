"""Data access layer for users."""

from app.users.models import User
from app.dao.base_dao import BaseDAO


class UsersDAO(BaseDAO[User]):
    """DAO for ``User`` model CRUD operations."""

    model = User
