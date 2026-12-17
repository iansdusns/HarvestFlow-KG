from fastapi import FastAPI, Depends, Body
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text, func
from datetime import date, timedelta
from sqlalchemy.orm import Session
from database import engine, SessionLocal
from models import Product, Supplier, Order, DailyUsage, MenuItem
from database import Base


from ml_model import forecast_next_7_days
from schemas import (
    ProductCreate, ProductResponse,
    SupplierCreate, SupplierResponse,
    OrderCreate, OrderResponse,
    DailyUsageCreate, DailyUsageResponse
)
# Create database tables if they do not exist
Base.metadata.create_all(bind=engine)
# Create our backend application
app = FastAPI(title="HarvestFlow KG")


# CORS: allows the frontend (HTML page) to call this backend from the browser.
# "*" is fine for a local demo. For real deployment, list exact addresses here.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# Database session
def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


# Main page
@app.get("/")
def home():
    return {
        "message": "HarvestFlow KG backend is running!"
    }


# Check if backend is working
@app.get("/api/health")
def health():
    return {
        "status": "ok"
    }


# Check connection to MySQL
@app.get("/api/db-check")
def db_check():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "database": "connected",
            "status": "ok"
        }

    except Exception as error:
        return {
            "database": "error",
            "details": str(error)
        }


# Get all products
@app.get("/api/products", response_model=list[ProductResponse])
def get_products(db: Session = Depends(get_db)):
    products = db.query(Product).all()
    return products


# Add a new product
@app.post("/api/products", response_model=ProductResponse)
def create_product(
    product: ProductCreate,
    db: Session = Depends(get_db)
):
    new_product = Product(
        name=product.name,
        unit=product.unit,
        price=product.price,
        stock_quantity=product.stock_quantity
    )

    db.add(new_product)
    db.commit()
    db.refresh(new_product)

    return new_product
@app.get("/api/suppliers", response_model=list[SupplierResponse])
def get_suppliers(db: Session = Depends(get_db)):
    suppliers = db.query(Supplier).all()
    return suppliers


@app.post("/api/suppliers", response_model=SupplierResponse)
def create_supplier(supplier: SupplierCreate, db: Session = Depends(get_db)):
    new_supplier = Supplier(
        name=supplier.name,
        phone=supplier.phone,
        address=supplier.address
    )

    db.add(new_supplier)
    db.commit()
    db.refresh(new_supplier)

    return new_supplier
@app.get("/api/orders", response_model=list[OrderResponse])
def get_orders(db: Session = Depends(get_db)):
    orders = db.query(Order).all()
    return orders


@app.post("/api/orders", response_model=OrderResponse)
def create_order(order: OrderCreate, db: Session = Depends(get_db)):
    new_order = Order(
        supplier_id=order.supplier_id,
        product_id=order.product_id,
        quantity=order.quantity
    )

    db.add(new_order)
    db.commit()
    db.refresh(new_order)

    return new_order
@app.post("/api/orders/{order_id}/receive")
def receive_order(order_id: int, db: Session = Depends(get_db)):

    # Find the order
    order = db.query(Order).filter(Order.id == order_id).first()

    if not order:
        return {"error": "Order not found"}

    # Prevent receiving the same order twice
    if order.status == "received":
        return {"error": "Order has already been received"}

    # Find the product
    product = db.query(Product).filter(Product.id == order.product_id).first()

    if not product:
        return {"error": "Product not found"}

    # Add received quantity to inventory
    product.stock_quantity += order.quantity

    # Update order status
    order.status = "received"

    # Save changes
    db.commit()
    db.refresh(order)
    db.refresh(product)

    return {
        "message": "Order received successfully",
        "order_id": order.id,
        "product": product.name,
        "added_quantity": float(order.quantity),
        "new_stock": float(product.stock_quantity),
        "status": order.status
    }
@app.get("/api/daily-usage", response_model=list[DailyUsageResponse])
def get_daily_usage(db: Session = Depends(get_db)):
    usage = db.query(DailyUsage).all()
    return usage


@app.post("/api/daily-usage", response_model=DailyUsageResponse)
def create_daily_usage(
    usage: DailyUsageCreate,
    db: Session = Depends(get_db)
):
    new_usage = DailyUsage(
        product_id=usage.product_id,
        quantity_used=usage.quantity_used,
        usage_date=usage.usage_date
    )

    db.add(new_usage)
    db.commit()
    db.refresh(new_usage)

    return new_usage


@app.get("/api/forecast/{product_id}")
def get_forecast(product_id: int, db: Session = Depends(get_db)):

    result = forecast_next_7_days(db, product_id)

    if "error" in result:
        return result

    total_forecast = result["total_forecast"]

    return {
        "product_id": product_id,
        "average_daily_usage": round(total_forecast / 7, 2),
        "forecast_next_7_days": total_forecast,
        "method": result["method"],
        "history_records": result["history_records"],
        "data_type": result["data_type"]
    }
@app.get("/api/procurement/{product_id}")
def get_procurement_recommendation(
    product_id: int,
    db: Session = Depends(get_db)
):
    product = db.query(Product).filter(
        Product.id == product_id
    ).first()

    if product is None:
        return {"error": "Product not found"}

    forecast = get_forecast(product_id, db)["forecast_next_7_days"]

    stock = float(product.stock_quantity or 0)

    recommended_purchase = max(0, forecast - stock)

    return {
        "product_id": product.id,
        "product_name": product.name,
        "forecast_next_7_days": forecast,
        "current_stock": stock,
        "recommended_purchase": round(recommended_purchase, 2),
        "unit": product.unit
    }
@app.get("/api/procurement")
def get_all_procurement(db: Session = Depends(get_db)):
    products = db.query(Product).all()

    result = []

    for product in products:
        forecast = get_forecast(product.id, db)["forecast_next_7_days"]
        stock = float(product.stock_quantity or 0)

        recommended_purchase = max(0, forecast - stock)

        result.append({
            "product_id": product.id,
            "product_name": product.name,
            "forecast_next_7_days": forecast,
            "current_stock": stock,
            "recommended_purchase": round(recommended_purchase, 2),
            "unit": product.unit
        })

    return result
# Get ML forecast for the next 7 days
@app.get("/api/ml-forecast")
def get_ml_forecast(
    product_id: int = None,
    db: Session = Depends(get_db)
):
    result = forecast_next_7_days(db, product_id)

    return result

# Get Capito menu
@app.get("/api/menu")
def get_menu(db: Session = Depends(get_db)):
    items = db.query(MenuItem).order_by(MenuItem.category, MenuItem.name).all()

    return [
        {
            "id": item.id,
            "name": item.name,
            "category": item.category,
            "description": item.description,
            "price": float(item.price),
            "portion_weight_g": item.portion_weight_g,
            "source": item.source
        }
        for item in items
    ]


# Import menu items in bulk
@app.post("/api/menu/import")
def import_menu(
    items: list[dict] = Body(...),
    db: Session = Depends(get_db)
):
    added = 0

    for item in items:
        name = item.get("name")
        price = item.get("price_kgs", item.get("price"))

        if not name or price is None:
            continue

        existing = db.query(MenuItem).filter(
            MenuItem.name == name
        ).first()

        if existing:
            continue

        new_item = MenuItem(
            name=name,
            category=item.get("category"),
            description=item.get("description"),
            price=price,
            portion_weight_g=item.get("portion_weight_g"),
            source="Capito menu"
        )

        db.add(new_item)
        added += 1

    db.commit()

    return {
        "message": "Menu imported successfully",
        "added": added,
        "total": db.query(MenuItem).count()
    }
