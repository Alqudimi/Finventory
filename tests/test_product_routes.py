import pytest
from backend.models import Product


class TestProductRoutes:
    def test_create_product(self, client, auth_headers):
        response = client.post(
            "/api/products/",
            headers=auth_headers,
            json={
                "name": "Test Product",
                "sku": "SKU-001",
                "description": "A test product",
                "price": 99.99,
                "cost": 50.00,
                "quantity": 100,
                "category": "Electronics",
                "reorder_level": 10
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Test Product"
        assert data["sku"] == "SKU-001"
        assert data["price"] == 99.99
    
    def test_get_products(self, client, db, auth_headers):
        product1 = Product(name="Product 1", sku="SKU-1", price=10.00, cost=5.00, quantity=50)
        product2 = Product(name="Product 2", sku="SKU-2", price=20.00, cost=10.00, quantity=30)
        db.add_all([product1, product2])
        db.commit()
        
        response = client.get("/api/products/", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 2
    
    def test_get_low_stock_products(self, client, db, auth_headers):
        low_stock = Product(name="Low Stock", sku="LOW-1", price=10.00, cost=5.00, quantity=5, reorder_level=10)
        normal_stock = Product(name="Normal Stock", sku="NORM-1", price=10.00, cost=5.00, quantity=50, reorder_level=10)
        db.add_all([low_stock, normal_stock])
        db.commit()
        
        response = client.get("/api/products/low-stock", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert any(p["sku"] == "LOW-1" for p in data)
    
    def test_update_product(self, client, db, auth_headers):
        product = Product(name="Old Product", sku="OLD-1", price=50.00, cost=25.00, quantity=100)
        db.add(product)
        db.commit()
        db.refresh(product)
        
        response = client.put(
            f"/api/products/{product.id}",
            headers=auth_headers,
            json={
                "name": "Updated Product",
                "sku": "UPD-1",
                "description": "Updated description",
                "price": 75.00,
                "cost": 35.00,
                "quantity": 150,
                "category": "Updated",
                "reorder_level": 20
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Updated Product"
        assert data["price"] == 75.00
    
    def test_delete_product(self, client, db, auth_headers):
        product = Product(name="To Delete", sku="DEL-1", price=10.00, cost=5.00, quantity=10)
        db.add(product)
        db.commit()
        db.refresh(product)
        
        response = client.delete(f"/api/products/{product.id}", headers=auth_headers)
        
        assert response.status_code == 200
        
        deleted = db.query(Product).filter(Product.id == product.id).first()
        assert deleted is None
