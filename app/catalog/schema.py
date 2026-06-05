"""Pydantic schemas for catalog API requests and responses."""

from pydantic import BaseModel, ConfigDict



class ItemResponse(BaseModel):
    """Catalog item returned by read endpoints."""
    id: int
    item_name: str
    item_description: str | None

    model_config = ConfigDict(from_attributes=True)


class PostItemRequest(BaseModel):
    """Payload for creating or updating a catalog item."""

    item_name: str
    item_description: str | None