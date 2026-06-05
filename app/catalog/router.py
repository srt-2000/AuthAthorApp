"""REST API endpoints for catalog item management."""

from fastapi import APIRouter, HTTPException, Depends

from app.catalog.dao import CatalogDAO
from app.catalog.schema import ItemResponse, PostItemRequest
from app.users.dependicies import require_roles
from app.users.models import User, Role

router = APIRouter(prefix="/catalog", tags=["WORK WITH CATALOG"])


@router.get("/",
            summary="GET all items",
            description="GET all ITEMS from Catalog",
            response_model=list[ItemResponse]
            )
async def get_all_items() -> list[ItemResponse]:
    """Return all catalog items.
    
    Returns:
        list[ItemResponse]: All items in the catalog.
    """
    items = await CatalogDAO.find_all()
    return [ItemResponse.model_validate(item) for item in items]



@router.get("/{item_id}",
            summary="GET one item with ID",
            description="GET one or None ITEMS with ID from Catalog",
            response_model=ItemResponse
            )
async def get_item_with_id(item_id: int) -> ItemResponse:
    """Return a single catalog item by ID.
    
    Args:
        item_id: Catalog item primary key.
        
    Returns:
        ItemResponse: Matching catalog item.
        
    Raises:
        HTTPException: 404 if item is not found.
    """
    item = await CatalogDAO.find_one_or_none_by_id(item_id)

    if not item:
        raise HTTPException(status_code=404, detail="Item NOT found")
    return ItemResponse.model_validate(item)



@router.post("/create_item",
             summary="CREATE new item - for manager and admin only",
             description="Create new item in catalog",
             response_model=ItemResponse
            )
async def create_item(
    item_create: PostItemRequest,
    current_user: User = Depends(require_roles(Role.manager, Role.admin))
) -> ItemResponse:
    """Create a new catalog item.
    
    Args:
        item_create: Item name and description.
        current_user: Authenticated manager or admin.
        
    Returns:
        ItemResponse: Created catalog item.
        
    Raises:
        HTTPException: 500 if database insert fails.
    """

    try:
        new_item = await CatalogDAO.add(
            item_name=item_create.item_name,
            item_description=item_create.item_description
            )

        return ItemResponse.model_validate(new_item)

    except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Error creating item: {str(e)}"
            )



@router.put("/update_item/{item_id}",
            summary="UPDATE item - for manager and admin only",
            description="UPDATE item in catalog",
            response_model=ItemResponse
            )
async def update_item(
    item_id: int, 
    item_update: PostItemRequest,
    current_user: User = Depends(require_roles(Role.manager, Role.admin))
) -> ItemResponse:
    """Update an existing catalog item.
    
    Args:
        item_id: Catalog item primary key.
        item_update: New name and description.
        current_user: Authenticated manager or admin.
        
    Returns:
        ItemResponse: Updated catalog item.
        
    Raises:
        HTTPException: 404 if item is not found, 500 if update fails.
    """
    existing_item = await CatalogDAO.find_one_or_none_by_id(item_id)

    if not existing_item:
        raise HTTPException(
            status_code=404,
            detail="Item not found"
        )

    try:
        update_data = item_update.model_dump()
        updated_rows = await CatalogDAO.update(
            filter_by={"id": item_id},
            **update_data
        )

        if updated_rows == 0:
            raise HTTPException(
                status_code=500,
                detail="Failed to update item"
            )

        updated_item = await CatalogDAO.find_one_or_none_by_id(item_id)
        return ItemResponse.model_validate(updated_item)

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error updating item: {str(e)}"
        )


@router.delete("/delete/{item_id}",
               summary="DELETE item - for admin and manager only")
async def delete_item(
    item_id: int,
    current_user: User = Depends(require_roles(Role.manager, Role.admin))
) -> dict[str, str]:
    """Delete a catalog item by ID.
    
    Args:
        item_id: Catalog item primary key.
        current_user: Authenticated manager or admin.
        
    Returns:
        dict[str, str]: Success message.
        
    Raises:
        HTTPException: 404 if item is not found, 500 if delete fails.
    """
    existing_item = await CatalogDAO.find_one_or_none_by_id(item_id)
    if not existing_item:
        raise HTTPException(
            status_code=404,
            detail="Item not found"
        )

    try:
        deleted_rows = await CatalogDAO.delete(id=item_id)

        if deleted_rows == 0:
            raise HTTPException(
                status_code=500,
                detail="Failed to delete item"
            )

        return {"message": f"Item {item_id} deleted successfully"}

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error deleting item: {str(e)}"
        )
