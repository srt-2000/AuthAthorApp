"""Data access layer for catalog items."""

from app.catalog.models import Item
from app.dao.base_dao import BaseDAO


class CatalogDAO(BaseDAO[Item]):
    """DAO for ``Item`` model CRUD operations."""

    model = Item