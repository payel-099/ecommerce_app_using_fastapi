from pydantic import BaseModel

class ProductCreate(BaseModel):
    name: str
    description: str
    price: float
    quantity: int

class ProductResponse(ProductCreate):
    id: int

    class Config:
        from_attributes = True  # replaces orm_mode=True
        orm_mode = True