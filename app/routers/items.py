from fastapi import APIRouter, HTTPException, Path, Query
from pydantic import BaseModel, Field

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
    if item_id not in fake_df:
        raise HTTPException(status_code=404, detail="Item not found")
    return {"item_id": item_id, "q": q}


@router.put("/{item_id}")
def update_item(item_id: int, item: Item):
    if item_id not in fake_df:
        raise HTTPException(status_code=404, detail="Item not found")
    for existing_id, data in fake_df[item_id]:
        if existing_id != item_id and data.get("name") == item.name:
            raise HTTPException(status_code=400, detail="Item with this name already exists")

    fake_df[item_id] = item.model_dump()
    return {"item_id": item_id, "item": item}


@router.post("/", response_model=Item)
def create_item(item: Item):
    return item
