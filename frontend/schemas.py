from pydantic import BaseModel

# --- Base Schema (shared fields) ---
class ProductBase(BaseModel):
    name: str
    description: str
    price: float
    quantity: int

# --- Used for creating a product ---
class ProductCreate(ProductBase):
    pass

# --- Used for returning data (includes ID) ---
class ProductResponse(ProductBase):
    id: int

    class Config:
        orm_mode = True  # ✅ enables ORM compatibility for SQLAlchemy models
