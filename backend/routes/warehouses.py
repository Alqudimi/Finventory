from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from backend.models import Warehouse, WarehouseStock, StockTransfer, Product
from backend.services.schemas import (
    WarehouseCreate, WarehouseResponse,
    WarehouseStockCreate, WarehouseStockResponse,
    StockTransferCreate, StockTransferResponse
)
from backend.utils.database import get_db
from backend.utils.auth import get_current_user
from backend.models.user import User

router = APIRouter(prefix="/api/warehouses", tags=["Warehouses"])

@router.get("/", response_model=List[WarehouseResponse])
def get_warehouses(
    skip: int = 0,
    limit: int = 100,
    active_only: bool = True,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Warehouse)
    
    if active_only:
        query = query.filter(Warehouse.is_active == True)
    
    warehouses = query.offset(skip).limit(limit).all()
    return warehouses

@router.get("/{warehouse_id}", response_model=WarehouseResponse)
def get_warehouse(
    warehouse_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    warehouse = db.query(Warehouse).filter(Warehouse.id == warehouse_id).first()
    if not warehouse:
        raise HTTPException(status_code=404, detail="Warehouse not found")
    return warehouse

@router.post("/", response_model=WarehouseResponse)
def create_warehouse(
    warehouse: WarehouseCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    db_warehouse = db.query(Warehouse).filter(Warehouse.code == warehouse.code).first()
    if db_warehouse:
        raise HTTPException(status_code=400, detail="Warehouse code already exists")
    
    new_warehouse = Warehouse(**warehouse.dict())
    db.add(new_warehouse)
    db.commit()
    db.refresh(new_warehouse)
    return new_warehouse

@router.put("/{warehouse_id}", response_model=WarehouseResponse)
def update_warehouse(
    warehouse_id: int,
    warehouse: WarehouseCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    db_warehouse = db.query(Warehouse).filter(Warehouse.id == warehouse_id).first()
    if not db_warehouse:
        raise HTTPException(status_code=404, detail="Warehouse not found")
    
    for key, value in warehouse.dict().items():
        setattr(db_warehouse, key, value)
    
    db.commit()
    db.refresh(db_warehouse)
    return db_warehouse

@router.delete("/{warehouse_id}")
def delete_warehouse(
    warehouse_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    warehouse = db.query(Warehouse).filter(Warehouse.id == warehouse_id).first()
    if not warehouse:
        raise HTTPException(status_code=404, detail="Warehouse not found")
    
    db.delete(warehouse)
    db.commit()
    return {"message": "Warehouse deleted successfully"}

@router.get("/{warehouse_id}/stock", response_model=List[WarehouseStockResponse])
def get_warehouse_stock(
    warehouse_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    stock = db.query(WarehouseStock).filter(WarehouseStock.warehouse_id == warehouse_id).all()
    return stock

@router.post("/stock", response_model=WarehouseStockResponse)
def create_warehouse_stock(
    stock: WarehouseStockCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    new_stock = WarehouseStock(**stock.dict())
    db.add(new_stock)
    db.commit()
    db.refresh(new_stock)
    return new_stock

@router.post("/transfers", response_model=StockTransferResponse)
def create_stock_transfer(
    transfer: StockTransferCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    from_stock = db.query(WarehouseStock).filter(
        WarehouseStock.warehouse_id == transfer.from_warehouse_id,
        WarehouseStock.product_id == transfer.product_id
    ).first()
    
    if not from_stock or from_stock.quantity < transfer.quantity:
        raise HTTPException(status_code=400, detail="Insufficient stock in source warehouse")
    
    from_stock.quantity -= transfer.quantity
    
    to_stock = db.query(WarehouseStock).filter(
        WarehouseStock.warehouse_id == transfer.to_warehouse_id,
        WarehouseStock.product_id == transfer.product_id
    ).first()
    
    if to_stock:
        to_stock.quantity += transfer.quantity
    else:
        to_stock = WarehouseStock(
            warehouse_id=transfer.to_warehouse_id,
            product_id=transfer.product_id,
            quantity=transfer.quantity
        )
        db.add(to_stock)
    
    new_transfer = StockTransfer(**transfer.dict())
    db.add(new_transfer)
    db.commit()
    db.refresh(new_transfer)
    return new_transfer
