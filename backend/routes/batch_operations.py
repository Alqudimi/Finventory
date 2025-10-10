from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from typing import List
import csv
from io import StringIO
from backend.utils.database import get_db
from backend.utils.auth import get_current_user
from backend.models.user import User
from backend.models import Product, Customer, Supplier
from backend.services.schemas import ProductCreate, CustomerCreate, SupplierCreate

router = APIRouter(prefix="/api/batch", tags=["Batch Operations"])

@router.post("/products/import")
async def import_products(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Only CSV files are supported")
    
    content = await file.read()
    csv_content = StringIO(content.decode('utf-8'))
    csv_reader = csv.DictReader(csv_content)
    
    imported_count = 0
    errors = []
    
    for row_num, row in enumerate(csv_reader, start=1):
        try:
            product = Product(
                name=row.get('name', ''),
                sku=row.get('sku', ''),
                description=row.get('description', ''),
                category=row.get('category', ''),
                unit_price=float(row.get('unit_price', 0)),
                cost_price=float(row.get('cost_price', 0)),
                quantity=int(row.get('quantity', 0)),
                reorder_level=int(row.get('reorder_level', 10)),
                unit=row.get('unit', 'pcs')
            )
            db.add(product)
            imported_count += 1
        except Exception as e:
            errors.append(f"Row {row_num}: {str(e)}")
    
    db.commit()
    
    return {
        "imported_count": imported_count,
        "errors": errors
    }

@router.post("/customers/import")
async def import_customers(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Only CSV files are supported")
    
    content = await file.read()
    csv_content = StringIO(content.decode('utf-8'))
    csv_reader = csv.DictReader(csv_content)
    
    imported_count = 0
    errors = []
    
    for row_num, row in enumerate(csv_reader, start=1):
        try:
            customer = Customer(
                name=row.get('name', ''),
                email=row.get('email'),
                phone=row.get('phone'),
                address=row.get('address'),
                company=row.get('company')
            )
            db.add(customer)
            imported_count += 1
        except Exception as e:
            errors.append(f"Row {row_num}: {str(e)}")
    
    db.commit()
    
    return {
        "imported_count": imported_count,
        "errors": errors
    }

@router.post("/suppliers/import")
async def import_suppliers(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Only CSV files are supported")
    
    content = await file.read()
    csv_content = StringIO(content.decode('utf-8'))
    csv_reader = csv.DictReader(csv_content)
    
    imported_count = 0
    errors = []
    
    for row_num, row in enumerate(csv_reader, start=1):
        try:
            supplier = Supplier(
                name=row.get('name', ''),
                email=row.get('email'),
                phone=row.get('phone'),
                address=row.get('address'),
                company=row.get('company')
            )
            db.add(supplier)
            imported_count += 1
        except Exception as e:
            errors.append(f"Row {row_num}: {str(e)}")
    
    db.commit()
    
    return {
        "imported_count": imported_count,
        "errors": errors
    }

@router.delete("/products")
def bulk_delete_products(
    product_ids: List[int],
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    deleted_count = 0
    for product_id in product_ids:
        product = db.query(Product).filter(Product.id == product_id).first()
        if product:
            db.delete(product)
            deleted_count += 1
    
    db.commit()
    return {"deleted_count": deleted_count}

@router.put("/products/update-prices")
def bulk_update_prices(
    adjustment_percentage: float,
    category: str = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Product)
    
    if category:
        query = query.filter(Product.category == category)
    
    products = query.all()
    updated_count = 0
    
    for product in products:
        product.unit_price = product.unit_price * (1 + adjustment_percentage / 100)
        updated_count += 1
    
    db.commit()
    return {"updated_count": updated_count}
