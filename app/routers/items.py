import logging
from fastapi import APIRouter, HTTPException, Path, Query
from pydantic import BaseModel, Field

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

fake_df = {
    1: {"name": "Foo", "price": 50.2, "is_offer": True},
    2: {"name": "Bar", "price": 62, "is_offer": False}
}


class Item(BaseModel):
    name: str = Field(..., title="Название", example="Телефон")
    price: float = Field(..., gt=0, title="Цена", example=199.99)
    is_offer: bool | None = Field(None, title="Акционный товар")


router = APIRouter(prefix="/items", tags=["items"])


@router.get("/{item_id}")
def read_item(
        item_id: int = Path(..., title="ID товара", ge=1),
        q: str | None = Query(None, title="Поисковый запрос", max_length=50)
):
    logger.info("GET /items/%s q=%s", item_id, q)
    if item_id not in fake_df:
        logger.warning("Item %s not found", item_id)
        raise HTTPException(status_code=404, detail="Item not found")
    return {"item_id": item_id, "q": q}


@router.put("/{item_id}")
def update_item(item_id: int, item: Item):
    logger.info("PUT /items/%s payload=%s", item_id, item.model_dump())
    if item_id not in fake_df:
        logger.warning("Update failed: item %s not found", item_id)
        raise HTTPException(status_code=404, detail="Item not found")
    for existing_id, data in fake_df[item_id]:
        if existing_id != item_id and data.get("name") == item.name:
            logger.warning("Update failed: name '%s' already exists (id=%s)", item.name, existing_id)
            raise HTTPException(status_code=400, detail="Item with this name already exists")

    fake_df[item_id] = item.model_dump()
    logger.info("Item %s updated", item_id)
    return {"item_id": item_id, "item": item}


@router.post("/", response_model=Item)
def create_item(item: Item):
    logger.info("POST /items payload=%s", item.model_dump())
    return item
