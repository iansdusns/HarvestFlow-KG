from sqlalchemy import Column, Integer, String, DECIMAL, TIMESTAMP, text
from database import Base
# Cafe table
class Cafe(Base):
    __tablename__ = "cafes"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    address = Column(String(255))
    created_at = Column(
        TIMESTAMP,
        server_default=text("CURRENT_TIMESTAMP")
    )
# Product table
class Product(Base):
    __tablename__ = "products"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    unit = Column(String(20), nullable=False)
    price = Column(DECIMAL(10, 2))
    stock_quantity = Column(DECIMAL(10, 2), nullable=False, default=0)
# Supplier table
class Supplier(Base):
    __tablename__ = "suppliers"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    phone = Column(String(30))
    address = Column(String(255))
class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)
    supplier_id = Column(Integer, nullable=False)
    product_id = Column(Integer, nullable=False)
    quantity = Column(DECIMAL(10, 2), nullable=False)
    status = Column(String(30), default="pending")
    created_at = Column(
        TIMESTAMP,
        server_default=text("CURRENT_TIMESTAMP")
    )
from sqlalchemy import Date

class DailyUsage(Base):
    __tablename__ = "daily_usage"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, nullable=False)
    quantity_used = Column(DECIMAL(10, 2), nullable=False)
    usage_date = Column(Date, nullable=False)    

# Capito menu table
class MenuItem(Base):
    __tablename__ = "menu_items"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    category = Column(String(100))
    description = Column(String(1000))
    price = Column(DECIMAL(10, 2), nullable=False)
    portion_weight_g = Column(Integer)
    source = Column(String(100), default="Capito menu")
