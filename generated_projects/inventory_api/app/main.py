from fastapi import FastAPI, HTTPException, Depends, Query
from fastapi.responses import JSONResponse
from typing import List, Optional
from pydantic import BaseModel, Field, PositiveInt, condecimal
from sqlalchemy import create_engine, Column, Integer, String, ForeignKey, DateTime, Numeric, Enum, func, inspect
from sqlalchemy.orm import sessionmaker, declarative_base, relationship, Session
from sqlalchemy.exc import IntegrityError
from datetime import datetime
import enum

DATABASE_URL = "sqlite:///./inventory.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# -------------------
# Database Models
# -------------------
class Category(Base):
    __tablename__ = "categories"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False, index=True)
    description = Column(String, nullable=True)
    products = relationship("Product", back_populates="category", cascade="all, delete")

class Product(Base):
    __tablename__ = "products"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    sku = Column(String, unique=True, nullable=False)
    description = Column(String, nullable=True)
    price = Column(Numeric(10,2), nullable=False)
    quantity = Column(Integer, nullable=False)
    reorder_level = Column(Integer, nullable=False)
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=False)
    category = relationship("Category", back_populates="products")
    movements = relationship("StockMovement", back_populates="product", cascade="all, delete-orphan")

class MovementType(str, enum.Enum):
    stock_in = "stock_in"
    stock_out = "stock_out"

class StockMovement(Base):
    __tablename__ = "stock_movements"
    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    movement_type = Column(Enum(MovementType), nullable=False)
    quantity = Column(Integer, nullable=False)
    note = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    product = relationship("Product", back_populates="movements")

Base.metadata.create_all(bind=engine)

# -------------------
# Pydantic Schemas
# -------------------
class CategoryCreate(BaseModel):
    name: str
    description: Optional[str] = None

class CategoryOut(BaseModel):
    id: int
    name: str
    description: Optional[str]
    class Config:
        orm_mode = True

class ProductCreate(BaseModel):
    name: str
    sku: str
    description: Optional[str] = None
    price: condecimal(gt=0, decimal_places=2)
    quantity: PositiveInt
    reorder_level: PositiveInt
    category_id: int

class ProductUpdate(BaseModel):
    name: Optional[str]
    sku: Optional[str]
    description: Optional[str]
    price: Optional[condecimal(gt=0, decimal_places=2)]
    quantity: Optional[PositiveInt]
    reorder_level: Optional[PositiveInt]
    category_id: Optional[int]

class ProductOut(BaseModel):
    id: int
    name: str
    sku: str
    description: Optional[str]
    price: condecimal(gt=0, decimal_places=2)
    quantity: int
    reorder_level: int
    category: CategoryOut
    class Config:
        orm_mode = True

class StockMovementCreate(BaseModel):
    product_id: int
    movement_type: MovementType
    quantity: PositiveInt
    note: Optional[str] = None

class StockMovementOut(BaseModel):
    id: int
    product_id: int
    movement_type: MovementType
    quantity: int
    note: Optional[str]
    created_at: datetime
    class Config:
        orm_mode = True

class ReportSummary(BaseModel):
    total_value: condecimal(gt=0, decimal_places=2)
    total_products: int
    low_stock_count: int

# -------------------
# Dependency
# -------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# -------------------
# FastAPI App
# -------------------
app = FastAPI(title="Inventory Management API")

# ---------- Category Routes ----------
@app.post("/api/categories", response_model=CategoryOut)
def create_category(category: CategoryCreate, db: Session = Depends(get_db)):
    db_cat = Category(name=category.name, description=category.description)
    db.add(db_cat)
    try:
        db.commit()
        db.refresh(db_cat)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Category name must be unique")
    return db_cat

@app.get("/api/categories", response_model=List[CategoryOut])
def list_categories(db: Session = Depends(get_db)):
    return db.query(Category).all()

# ---------- Product Routes ----------
@app.post("/api/products", response_model=ProductOut)
def create_product(product: ProductCreate, db: Session = Depends(get_db)):
    db_product = Product(**product.dict())
    db.add(db_product)
    try:
        db.commit()
        db.refresh(db_product)
    except IntegrityError as e:
        db.rollback()
        raise HTTPException(status_code=400, detail="SKU must be unique")
    return db_product

@app.get("/api/products", response_model=List[ProductOut])
def list_products(name: Optional[str] = Query(None), sku: Optional[str] = Query(None), page: int = Query(1, ge=1), size: int = Query(10, le=100), db: Session = Depends(get_db)):
    query = db.query(Product)
    if name:
        query = query.filter(Product.name.ilike(f"%{name}%"))
    if sku:
        query = query.filter(Product.sku.ilike(f"%{sku}%"))
    total = query.count()
    products = query.offset((page-1)*size).limit(size).all()
    return products

@app.get("/api/products/{product_id}", response_model=ProductOut)
def get_product(product_id: int, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product

@app.put("/api/products/{product_id}", response_model=ProductOut)
def update_product(product_id: int, product_in: ProductUpdate, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    for field, value in product_in.dict(exclude_unset=True).items():
        setattr(product, field, value)
    try:
        db.commit()
        db.refresh(product)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="SKU must be unique")
    return product

@app.delete("/api/products/{product_id}")
def delete_product(product_id: int, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    if product.movements:
        raise HTTPException(status_code=400, detail="Cannot delete product with movement history")
    db.delete(product)
    db.commit()
    return JSONResponse(content={"detail": "Product deleted"})

# ---------- Inventory Routes ----------
@app.post("/api/inventory/stock-in", response_model=StockMovementOut)
def stock_in(movement: StockMovementCreate, db: Session = Depends(get_db)):
    if movement.movement_type != MovementType.stock_in:
        raise HTTPException(status_code=400, detail="Incorrect movement type for stock-in")
    product = db.query(Product).filter(Product.id == movement.product_id).with_for_update().first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    product.quantity += movement.quantity
    movement_obj = StockMovement(product_id=movement.product_id, movement_type=MovementType.stock_in, quantity=movement.quantity, note=movement.note)
    db.add(movement_obj)
    db.commit()
    db.refresh(movement_obj)
    return movement_obj

@app.post("/api/inventory/stock-out", response_model=StockMovementOut)
def stock_out(movement: StockMovementCreate, db: Session = Depends(get_db)):
    if movement.movement_type != MovementType.stock_out:
        raise HTTPException(status_code=400, detail="Incorrect movement type for stock-out")
    product = db.query(Product).filter(Product.id == movement.product_id).with_for_update().first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    if product.quantity < movement.quantity:
        raise HTTPException(status_code=400, detail="Insufficient stock")
    product.quantity -= movement.quantity
    movement_obj = StockMovement(product_id=movement.product_id, movement_type=MovementType.stock_out, quantity=movement.quantity, note=movement.note)
    db.add(movement_obj)
    db.commit()
    db.refresh(movement_obj)
    return movement_obj

@app.get("/api/inventory/movements", response_model=List[StockMovementOut])
def get_movements(product_id: Optional[int] = Query(None), db: Session = Depends(get_db)):
    query = db.query(StockMovement)
    if product_id:
        query = query.filter(StockMovement.product_id == product_id)
    return query.all()

@app.get("/api/inventory/low-stock", response_model=List[ProductOut])
def low_stock_products(db: Session = Depends(get_db)):
    return db.query(Product).filter(Product.quantity <= Product.reorder_level).all()

# ---------- Reporting Routes ----------
@app.get("/api/reports/summary", response_model=ReportSummary)
def report_summary(db: Session = Depends(get_db)):
    total_value = db.query(func.sum(Product.price * Product.quantity)).scalar() or 0
    total_products = db.query(Product).count()
    low_stock_count = db.query(Product).filter(Product.quantity <= Product.reorder_level).count()
    return ReportSummary(total_value=total_value, total_products=total_products, low_stock_count=low_stock_count)

# ---------- Custom Error Handling ----------
@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc: HTTPException):
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})
