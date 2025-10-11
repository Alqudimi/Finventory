import pytest
from datetime import datetime, timedelta
from backend.models import Purchase, PurchaseStatus, Supplier, Product


class TestPurchaseRoutes:
    def test_create_purchase(self, client, db, auth_headers):
        supplier = Supplier(name="Test Supplier", email="supplier@test.com")
        product = Product(name="Test Product", sku="SKU-1", price=100, cost=50, quantity=10)
        db.add_all([supplier, product])
        db.commit()
        db.refresh(supplier)
        db.refresh(product)
        
        response = client.post(
            "/api/purchases/",
            headers=auth_headers,
            json={
                "supplier_id": supplier.id,
                "status": "DRAFT",
                "order_date": datetime.utcnow().isoformat(),
                "expected_date": (datetime.utcnow() + timedelta(days=7)).isoformat(),
                "items": [
                    {
                        "product_id": product.id,
                        "quantity": 5,
                        "unit_price": 50.00
                    }
                ]
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["supplier_id"] == supplier.id
    
    def test_create_purchase_unauthorized(self, client):
        response = client.post(
            "/api/purchases/",
            json={"supplier_id": 1, "status": "DRAFT"}
        )
        assert response.status_code == 401
    
    def test_update_purchase_status(self, client, db, auth_headers):
        supplier = Supplier(name="Test Supplier", email="test@test.com")
        db.add(supplier)
        db.commit()
        db.refresh(supplier)
        
        purchase = Purchase(
            purchase_number="PO-001",
            supplier_id=supplier.id,
            status=PurchaseStatus.DRAFT,
            order_date=datetime.utcnow(),
            expected_date=datetime.utcnow() + timedelta(days=7),
            subtotal=100,
            tax_amount=10,
            discount_amount=0,
            total=110
        )
        db.add(purchase)
        db.commit()
        db.refresh(purchase)
        
        response = client.patch(
            f"/api/purchases/{purchase.id}/status",
            headers=auth_headers,
            json={"status": "ORDERED"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ORDERED"
