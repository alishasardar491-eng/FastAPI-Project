
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional

# Create FastAPI application
app = FastAPI(
    title="FastAPI CRUD Application",
    description="A simple API to manage items using CRUD operations",
    version="1.0.0"
)


# HOME PAGE
@app.get("/")
def home():
    return {
        "message": "Welcome to my FastAPI CRUD Application!"
    }


# Pydantic model (data schema)
class Item(BaseModel):
    id: int
    name: str
    price: float
    in_stock: bool = True


# Pydantic model for partial updates
class ItemUpdate(BaseModel):
    name: Optional[str] = None
    price: Optional[float] = None
    in_stock: Optional[bool] = None


# Temporary in-memory database
items_db = []


# CREATE - POST
@app.post("/items", response_model=Item)
def create_item(item: Item):

    for existing_item in items_db:
        if existing_item.id == item.id:
            raise HTTPException(
                status_code=400,
                detail="Item with this ID already exists"
            )

    items_db.append(item)
    return item


# READ ALL - GET
@app.get("/items", response_model=list[Item])
def get_all_items():
    return items_db


# READ ONE - GET BY ID
@app.get("/items/{item_id}", response_model=Item)
def get_single_item(item_id: int):

    for item in items_db:
        if item.id == item_id:
            return item

    raise HTTPException(
        status_code=404,
        detail="Item not found"
    )


# UPDATE - PUT (Replace entire item)
@app.put("/items/{item_id}", response_model=Item)
def update_item(item_id: int, updated_item: Item):

    for index, item in enumerate(items_db):
        if item.id == item_id:

            # Ensure the URL ID and body ID match
            if updated_item.id != item_id:
                raise HTTPException(
                    status_code=400,
                    detail="Item ID in URL and body must match"
                )

            items_db[index] = updated_item
            return updated_item

    raise HTTPException(
        status_code=404,
        detail="Item not found"
    )


# PATCH - Partially update item
@app.patch("/items/{item_id}", response_model=Item)
def patch_item(item_id: int, item_update: ItemUpdate):

    for index, existing_item in enumerate(items_db):

        if existing_item.id == item_id:

            update_data = item_update.model_dump(
                exclude_unset=True
            )

            updated_item_data = existing_item.model_dump()
            updated_item_data.update(update_data)

            updated_item = Item(**updated_item_data)
            items_db[index] = updated_item

            return updated_item

    raise HTTPException(
        status_code=404,
        detail="Item not found"
    )


# DELETE - DELETE
@app.delete("/items/{item_id}")
def delete_item(item_id: int):

    for index, item in enumerate(items_db):

        if item.id == item_id:
            items_db.pop(index)

            return {
                "message": "Item deleted successfully",
                "deleted_item_id": item_id
            }

    raise HTTPException(
        status_code=404,
        detail="Item not found"
    )
