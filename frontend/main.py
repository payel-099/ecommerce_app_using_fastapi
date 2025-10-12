from fastapi import Depends, FastAPI, HTTPException, Request
from database import Session as DBSession
from fastapi.middleware.cors import CORSMiddleware

import database_models
from database_models import Product  # ✅ Correct import
from schemas import ProductCreate, ProductResponse
from sqlalchemy.orm import Session, sessionmaker
from database import engine
from typing import List
import database_models

app = FastAPI()


app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000","http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
@app.on_event("startup")
def on_startup():
    # Create tables if they do not exist
    database_models.Base.metadata.create_all(bind=engine)


@app.get("/")
def greet():
    return {"message": "Welcome to the Python world!"}


# 🧠 Temporary in-memory products list (you can later move this to DB)
products = [
    Product(id=1, name="Laptop", description="Dell XPS 13", price=1000, quantity=5),
    Product(id=2, name="Smartphone", description="Google Pixel 6", price=800, quantity=10),
    Product(id=3, name="Headphones", description="Sony WH-1000XM4", price=350, quantity=15),
    Product(id=4, name="Smartwatch", description="Apple Watch Series 6", price=400, quantity=8),
    Product(id=5, name="Tablet", description="iPad Air", price=600, quantity=12),
    Product(id=6, name="Camera", description="Canon EOS R5", price=3500, quantity=3),
    Product(id=7, name="Monitor", description="LG UltraFine 5K", price=1300, quantity=7),
    Product(id=8, name="Keyboard", description="Logitech MX Keys", price=100, quantity=20),
    Product(id=9, name="Mouse", description="Logitech MX Master 3", price=100, quantity=25),
    Product(id=10, name="Printer", description="HP LaserJet Pro", price=200, quantity=4)
]

def get_db():
    db = DBSession()
    try:
        yield db
    finally:
        db.close()

def init_db():
    db = Session()

    for product in products:
        db.add(database_models.Product())
        
    db.commit()

# ✅ Get all products
@app.get("/")
def greet():
    return {"message": "Welcome to the Python world!"}

@app.get("/products/", response_model=List[ProductResponse])
def get_all_products(db: Session = Depends(get_db)):
    db_products = db.query(database_models.Product).all()
    return db_products

@app.get("/products/{product_id}", response_model=ProductResponse)
def get_product_by_id(product_id: int, db: Session = Depends(get_db)):
    db_product = db.query(database_models.Product).filter(database_models.Product.id == product_id).first()
    if db_product:
        return db_product
    raise HTTPException(status_code=404, detail="Product not found")


@app.post("/products/", response_model=ProductResponse, status_code=201)
async def add_product(request: Request, db: Session = Depends(get_db)):
    data = await request.json()
    print("Incoming JSON:", data)
    product = ProductCreate(**data)
    new_product = Product(
        name=product.name,
        description=product.description,
        price=product.price,
        quantity=product.quantity
    )
    db.add(new_product)
    db.commit()
    db.refresh(new_product)
    return new_product




@app.put("/products/{product_id}", response_model=ProductResponse)
def update_product(product_id: int, updated_product: ProductCreate, db: Session = Depends(get_db)):
    # Fetch existing product from DB
    product = db.query(Product).filter(Product.id == product_id).first()

    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    # Update fields
    product.name = updated_product.name
    product.description = updated_product.description
    product.price = updated_product.price
    product.quantity = updated_product.quantity

    # Commit changes to DB
    db.commit()
    db.refresh(product)

    return product


@app.delete("/products/{product_id}")
def delete_product(product_id: int, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()
    
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    db.delete(product)
    db.commit()
    
    return "deleted successfully."