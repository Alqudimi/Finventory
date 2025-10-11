import pytest
from backend.models import Customer, Product, Supplier
from backend.models.user import UserRole


class TestAdminRoleAuthorization:
    """Admin role should have full access to all resources"""
    
    def test_admin_create_customer(self, client, auth_headers):
        response = client.post(
            "/api/customers/",
            headers=auth_headers,
            json={"name": "Test", "email": "test@test.com"}
        )
        assert response.status_code == 200, "Admin should create customers"
    
    def test_admin_create_product(self, client, auth_headers):
        response = client.post(
            "/api/products/",
            headers=auth_headers,
            json={"name": "Test", "sku": "SKU1", "price": 100, "cost": 50, "quantity": 10}
        )
        assert response.status_code == 200, "Admin should create products"
    
    def test_admin_create_supplier(self, client, auth_headers):
        response = client.post(
            "/api/suppliers/",
            headers=auth_headers,
            json={"name": "Test Supplier", "email": "supplier@test.com"}
        )
        assert response.status_code == 200, "Admin should create suppliers"


class TestAccountantRoleAuthorization:
    """Accountant role should have limited access - financial operations only"""
    
    def test_accountant_read_invoices(self, client, accountant_headers):
        response = client.get("/api/invoices/", headers=accountant_headers)
        assert response.status_code == 200, "Accountant should read invoices"
    
    def test_accountant_read_payments(self, client, accountant_headers):
        response = client.get("/api/payments/", headers=accountant_headers)
        assert response.status_code == 200, "Accountant should read payments"
    
    def test_accountant_read_transactions(self, client, accountant_headers):
        response = client.get("/api/transactions/", headers=accountant_headers)
        assert response.status_code == 200, "Accountant should read transactions"
    
    def test_accountant_cannot_delete_customer(self, client, db, accountant_headers):
        customer = Customer(name="Test", email="test@test.com")
        db.add(customer)
        db.commit()
        db.refresh(customer)
        
        response = client.delete(f"/api/customers/{customer.id}", headers=accountant_headers)
        assert response.status_code == 403, "Accountant should not delete customers"
    
    def test_accountant_cannot_delete_product(self, client, db, accountant_headers):
        product = Product(name="Test", sku="SKU1", price=100, cost=50, quantity=10)
        db.add(product)
        db.commit()
        db.refresh(product)
        
        response = client.delete(f"/api/products/{product.id}", headers=accountant_headers)
        assert response.status_code == 403, "Accountant should not delete products"


class TestInventoryManagerRoleAuthorization:
    """Inventory manager should have access to inventory-related operations only"""
    
    def test_inventory_read_products(self, client, inventory_headers):
        response = client.get("/api/products/", headers=inventory_headers)
        assert response.status_code == 200, "Inventory manager should read products"
    
    def test_inventory_create_product(self, client, inventory_headers):
        response = client.post(
            "/api/products/",
            headers=inventory_headers,
            json={"name": "Test", "sku": "SKU1", "price": 100, "cost": 50, "quantity": 10}
        )
        assert response.status_code == 200, "Inventory manager should create products"
    
    def test_inventory_read_warehouses(self, client, inventory_headers):
        response = client.get("/api/warehouses/", headers=inventory_headers)
        assert response.status_code == 200, "Inventory manager should read warehouses"
    
    def test_inventory_forbidden_from_invoices(self, client, db, auth_headers, inventory_headers):
        from backend.models import Invoice, InvoiceStatus, Customer
        from datetime import datetime, timedelta
        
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
            subtotal=100,
            tax_amount=10,
            discount_amount=0,
            total=110
        )
        db.add(invoice)
        db.commit()
        db.refresh(invoice)
        
        response = client.delete(f"/api/invoices/{invoice.id}", headers=inventory_headers)
        assert response.status_code == 403, "Inventory manager should be forbidden from deleting invoices"
    
    def test_inventory_forbidden_from_financial_reports(self, client, inventory_headers):
        response = client.get("/api/reports/profit-loss/pdf", headers=inventory_headers)
        assert response.status_code == 403, "Inventory manager should be forbidden from financial reports"


class TestCrossRoleForbiddenAccess:
    """Test that roles cannot access resources outside their permissions"""
    
    def test_accountant_forbidden_warehouse_create(self, client, accountant_headers):
        response = client.post(
            "/api/warehouses/",
            headers=accountant_headers,
            json={"name": "Warehouse", "code": "WH1", "location": "Location"}
        )
        assert response.status_code == 403, "Accountant should be forbidden from creating warehouses"
    
    def test_accountant_forbidden_product_delete(self, client, db, accountant_headers):
        from backend.models import Product
        
        product = Product(name="Test", sku="SKU1", price=100, cost=50, quantity=10)
        db.add(product)
        db.commit()
        db.refresh(product)
        
        response = client.delete(f"/api/products/{product.id}", headers=accountant_headers)
        assert response.status_code == 403, "Accountant should be forbidden from deleting products"
    
    def test_inventory_forbidden_payment_create(self, client, inventory_headers):
        response = client.post(
            "/api/payments/",
            headers=inventory_headers,
            json={"amount": 100, "payment_method": "CASH", "payment_date": "2024-01-01", "reference_number": "REF1", "status": "COMPLETED"}
        )
        assert response.status_code == 403, "Inventory manager should be forbidden from creating payments"
    
    def test_inventory_forbidden_tax_create(self, client, inventory_headers):
        response = client.post(
            "/api/taxes/",
            headers=inventory_headers,
            json={"name": "VAT", "code": "VAT20", "rate": 20, "is_active": True}
        )
        assert response.status_code == 403, "Inventory manager should be forbidden from creating taxes"
    
    def test_inventory_forbidden_invoice_update(self, client, db, inventory_headers):
        from backend.models import Invoice, InvoiceStatus, Customer
        from datetime import datetime, timedelta
        
        customer = Customer(name="Test", email="test@test.com")
        db.add(customer)
        db.commit()
        db.refresh(customer)
        
        invoice = Invoice(
            invoice_number="INV-UPD",
            customer_id=customer.id,
            status=InvoiceStatus.DRAFT,
            invoice_date=datetime.utcnow(),
            due_date=datetime.utcnow() + timedelta(days=30),
            subtotal=100,
            tax_amount=0,
            discount_amount=0,
            total=100
        )
        db.add(invoice)
        db.commit()
        db.refresh(invoice)
        
        response = client.patch(
            f"/api/invoices/{invoice.id}/status",
            headers=inventory_headers,
            json={"status": "SENT"}
        )
        assert response.status_code == 403, "Inventory manager should be forbidden from updating invoices"


class TestUnauthenticatedAccessDenied:
    """All protected endpoints must deny unauthenticated access with 401"""
    
    def test_unauthenticated_customers(self, client):
        assert client.get("/api/customers/").status_code == 401
        assert client.post("/api/customers/", json={}).status_code == 401
    
    def test_unauthenticated_products(self, client):
        assert client.get("/api/products/").status_code == 401
        assert client.post("/api/products/", json={}).status_code == 401
    
    def test_unauthenticated_invoices(self, client):
        assert client.get("/api/invoices/").status_code == 401
        assert client.post("/api/invoices/", json={}).status_code == 401
    
    def test_unauthenticated_payments(self, client):
        assert client.get("/api/payments/").status_code == 401
        assert client.post("/api/payments/", json={}).status_code == 401
    
    def test_unauthenticated_dashboard(self, client):
        assert client.get("/api/dashboard/metrics").status_code == 401
    
    def test_unauthenticated_analytics(self, client):
        assert client.get("/api/analytics/sales-trend").status_code == 401
    
    def test_unauthenticated_reports(self, client):
        assert client.get("/api/reports/sales/csv").status_code == 401
