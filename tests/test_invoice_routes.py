import pytest
from datetime import datetime, timedelta
from backend.models import Invoice, InvoiceStatus, Customer, Product


class TestInvoiceRoutes:
    def test_create_invoice(self, client, db, auth_headers):
        customer = Customer(name="Invoice Customer", email="invoice@test.com")
        product = Product(name="Test Product", sku="SKU-1", price=100.00, cost=50.00, quantity=10)
        db.add_all([customer, product])
        db.commit()
        db.refresh(customer)
        db.refresh(product)
        
        response = client.post(
            "/api/invoices/",
            headers=auth_headers,
            json={
                "customer_id": customer.id,
                "status": "DRAFT",
                "invoice_date": datetime.utcnow().isoformat(),
                "due_date": (datetime.utcnow() + timedelta(days=30)).isoformat(),
                "items": [
                    {
                        "product_id": product.id,
                        "quantity": 2,
                        "unit_price": 100.00
                    }
                ],
                "notes": "Test invoice"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["customer_id"] == customer.id
        assert data["status"] == "DRAFT"
    
    def test_get_invoices(self, client, db, auth_headers):
        customer = Customer(name="Test Customer", email="test@test.com")
        db.add(customer)
        db.commit()
        db.refresh(customer)
        
        invoice1 = Invoice(
            invoice_number="INV-001",
            customer_id=customer.id,
            status=InvoiceStatus.DRAFT,
            invoice_date=datetime.utcnow(),
            due_date=datetime.utcnow() + timedelta(days=30),
            subtotal=100.00,
            tax_amount=10.00,
            discount_amount=0.00,
            total=110.00
        )
        invoice2 = Invoice(
            invoice_number="INV-002",
            customer_id=customer.id,
            status=InvoiceStatus.SENT,
            invoice_date=datetime.utcnow(),
            due_date=datetime.utcnow() + timedelta(days=30),
            subtotal=200.00,
            tax_amount=20.00,
            discount_amount=0.00,
            total=220.00
        )
        db.add_all([invoice1, invoice2])
        db.commit()
        
        response = client.get("/api/invoices/", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 2
    
    def test_get_invoice_by_id(self, client, db, auth_headers):
        customer = Customer(name="Test Customer", email="test@test.com")
        db.add(customer)
        db.commit()
        db.refresh(customer)
        
        invoice = Invoice(
            invoice_number="INV-TEST",
            customer_id=customer.id,
            status=InvoiceStatus.DRAFT,
            invoice_date=datetime.utcnow(),
            due_date=datetime.utcnow() + timedelta(days=30),
            subtotal=100.00,
            tax_amount=10.00,
            discount_amount=0.00,
            total=110.00
        )
        db.add(invoice)
        db.commit()
        db.refresh(invoice)
        
        response = client.get(f"/api/invoices/{invoice.id}", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == invoice.id
        assert data["invoice_number"] == "INV-TEST"
    
    def test_update_invoice_status(self, client, db, auth_headers):
        customer = Customer(name="Test Customer", email="test@test.com")
        db.add(customer)
        db.commit()
        db.refresh(customer)
        
        invoice = Invoice(
            invoice_number="INV-STATUS",
            customer_id=customer.id,
            status=InvoiceStatus.DRAFT,
            invoice_date=datetime.utcnow(),
            due_date=datetime.utcnow() + timedelta(days=30),
            subtotal=100.00,
            tax_amount=10.00,
            discount_amount=0.00,
            total=110.00
        )
        db.add(invoice)
        db.commit()
        db.refresh(invoice)
        
        response = client.patch(
            f"/api/invoices/{invoice.id}/status",
            headers=auth_headers,
            json={"status": "SENT"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "SENT"
