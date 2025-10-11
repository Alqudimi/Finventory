import pytest
from backend.models import Product, Invoice, InvoiceStatus, Customer
from datetime import datetime, timedelta


class TestBarcodeRoutes:
    def test_generate_product_qr(self, client, db, auth_headers):
        product = Product(name="Test Product", sku="SKU-001", price=100, cost=50, quantity=10)
        db.add(product)
        db.commit()
        db.refresh(product)
        
        response = client.get(f"/api/barcodes/product/{product.id}/qr", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert "qr_code" in data
        assert data["qr_code"].startswith("data:image/png;base64,")
    
    def test_generate_product_barcode(self, client, db, auth_headers):
        product = Product(name="Test Product", sku="1234567890", price=100, cost=50, quantity=10)
        db.add(product)
        db.commit()
        db.refresh(product)
        
        response = client.get(f"/api/barcodes/product/{product.id}/barcode", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert "barcode" in data
    
    def test_generate_invoice_qr(self, client, db, auth_headers):
        customer = Customer(name="Test Customer", email="test@test.com")
        db.add(customer)
        db.commit()
        db.refresh(customer)
        
        invoice = Invoice(
            invoice_number="INV-001",
            customer_id=customer.id,
            status=InvoiceStatus.SENT,
            invoice_date=datetime.utcnow(),
            due_date=datetime.utcnow() + timedelta(days=30),
            subtotal=100,
            tax_amount=10,
            discount_amount=0,
            total=110
        )
        db.add(invoice)
        db.commit()
        db.refresh(invoice)
        
        response = client.get(f"/api/barcodes/invoice/{invoice.id}/qr", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert "qr_code" in data
    
    def test_generate_custom_qr(self, client, auth_headers):
        response = client.post(
            "/api/barcodes/generate/qr",
            headers=auth_headers,
            json={"data": "Custom QR Data"}
        )
        assert response.status_code == 200
        data = response.json()
        assert "qr_code" in data
    
    def test_barcode_routes_unauthorized(self, client):
        response = client.post("/api/barcodes/generate/qr", json={"data": "test"})
        assert response.status_code == 401
