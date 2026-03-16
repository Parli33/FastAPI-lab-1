from fastapi import APIRouter
from pydantic import BaseModel

class Item(BaseModel):
    name: str
    price: float
    is_offer: bool | None = None

router = APIRouter(prefix="/items", tags=["items"])

@router.get("/items/{item_id}")
def read_item(item_id: int, q: str | None = None):
    return {"item_id": item_id, "q": q}

@router.post("/items/", response_model=Item)
def create_item(item: Item):
    return item