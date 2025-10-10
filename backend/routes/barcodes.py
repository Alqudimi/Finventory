from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.utils.database import get_db
from backend.utils.auth import get_current_user
from backend.models.user import User
from backend.models import Product, Invoice
from backend.utils.barcode_generator import (
    generate_qr_code,
    generate_barcode,
    generate_product_qr,
    generate_invoice_qr
)

router = APIRouter(prefix="/api/barcodes", tags=["Barcodes"])

@router.get("/product/{product_id}/qr")
def get_product_qr(
    product_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    qr_code = generate_product_qr(product.id, product.name, product.sku)
    return {"qr_code": qr_code}

@router.get("/product/{product_id}/barcode")
def get_product_barcode(
    product_id: int,
    barcode_type: str = 'code128',
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    try:
        barcode_img = generate_barcode(product.sku, barcode_type)
        return {"barcode": barcode_img}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/invoice/{invoice_id}/qr")
def get_invoice_qr(
    invoice_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    invoice = db.query(Invoice).filter(Invoice.id == invoice_id).first()
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")
    
    customer = invoice.customer
    qr_code = generate_invoice_qr(
        invoice.invoice_number, 
        invoice.total, 
        customer.name if customer else "Unknown"
    )
    return {"qr_code": qr_code}

@router.post("/generate/qr")
def generate_custom_qr(
    data: str,
    size: int = 10,
    current_user: User = Depends(get_current_user)
):
    qr_code = generate_qr_code(data, size)
    return {"qr_code": qr_code}

@router.post("/generate/barcode")
def generate_custom_barcode(
    code: str,
    barcode_type: str = 'code128',
    current_user: User = Depends(get_current_user)
):
    try:
        barcode_img = generate_barcode(code, barcode_type)
        return {"barcode": barcode_img}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
