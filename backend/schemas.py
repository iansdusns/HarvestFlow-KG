from pydantic import BaseModel, ConfigDict
from decimal import Decimal
# Data required to create a product
class ProductCreate(BaseModel):
    name: str
    unit: str
    price: Decimal | None = None
    stock_quantity: Decimal = 0


class ProductResponse(BaseModel):
    id: int
    name: str
    unit: str
    price: Decimal | None = None
    stock_quantity: Decimal

    model_config = ConfigDict(from_attributes=True)
class SupplierCreate(BaseModel):
    name: str
    phone: str | None = None
    address: str | None = None


class SupplierResponse(BaseModel):
    id: int
    name: str
    phone: str | None = None
    address: str | None = None

    model_config = ConfigDict(from_attributes=True)
class OrderCreate(BaseModel):
    supplier_id: int
    product_id: int
    quantity: Decimal


class OrderResponse(BaseModel):
    id: int
    supplier_id: int
    product_id: int
    quantity: Decimal
    status: str

    model_config = ConfigDict(from_attributes=True)    
from datetime import date


class DailyUsageCreate(BaseModel):
    product_id: int
    quantity_used: Decimal
    usage_date: date


class DailyUsageResponse(BaseModel):
    id: int
    product_id: int
    quantity_used: Decimal
    usage_date: date

    model_config = ConfigDict(from_attributes=True)    