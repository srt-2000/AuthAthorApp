from app.catalog.models import Item
from app.dao.base_dao import BaseDAO


class CatalogDAO(BaseDAO):
    model = Item