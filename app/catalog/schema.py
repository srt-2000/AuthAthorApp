from pydantic import BaseModel, ConfigDict



class ItemResponse(BaseModel):
    id: int
    item_name: str
    item_description: str | None

    model_config = ConfigDict(from_attributes=True)


class PostItemRequest(BaseModel):
    item_name: str
    item_description: str | None