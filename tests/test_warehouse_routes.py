import pytest
from backend.models import Warehouse, WarehouseStock, Product


class TestWarehouseRoutes:
    def test_create_warehouse(self, client, auth_headers):
        response = client.post(
            "/api/warehouses/",
            headers=auth_headers,
            json={
                "name": "Main Warehouse",
                "code": "WH-001",
                "location": "123 Warehouse St"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Main Warehouse"
        assert data["code"] == "WH-001"
    
    def test_get_warehouses(self, client, db, auth_headers):
        warehouses = [
            Warehouse(name="Warehouse 1", code="WH-1", location="Location 1"),
            Warehouse(name="Warehouse 2", code="WH-2", location="Location 2")
        ]
        db.add_all(warehouses)
        db.commit()
        
        response = client.get("/api/warehouses/", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 2
    
    def test_get_warehouse_by_id(self, client, db, auth_headers):
        warehouse = Warehouse(name="Test Warehouse", code="WH-TEST", location="Test Location")
        db.add(warehouse)
        db.commit()
        db.refresh(warehouse)
        
        response = client.get(f"/api/warehouses/{warehouse.id}", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == warehouse.id
        assert data["code"] == "WH-TEST"
    
    def test_get_warehouse_stock(self, client, db, auth_headers):
        warehouse = Warehouse(name="Stock Warehouse", code="WH-STOCK", location="Stock Location")
        product = Product(name="Test Product", sku="SKU-001", price=100, cost=50, quantity=0)
        db.add_all([warehouse, product])
        db.commit()
        db.refresh(warehouse)
        db.refresh(product)
        
        stock = WarehouseStock(
            warehouse_id=warehouse.id,
            product_id=product.id,
            quantity=50
        )
        db.add(stock)
        db.commit()
        
        response = client.get(f"/api/warehouses/{warehouse.id}/stock", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
    
    def test_update_warehouse(self, client, db, auth_headers):
        warehouse = Warehouse(name="Old Warehouse", code="WH-OLD", location="Old Location")
        db.add(warehouse)
        db.commit()
        db.refresh(warehouse)
        
        response = client.put(
            f"/api/warehouses/{warehouse.id}",
            headers=auth_headers,
            json={
                "name": "Updated Warehouse",
                "code": "WH-UPD",
                "location": "Updated Location"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Updated Warehouse"
    
    def test_delete_warehouse(self, client, db, auth_headers):
        warehouse = Warehouse(name="To Delete", code="WH-DEL", location="Delete Location")
        db.add(warehouse)
        db.commit()
        db.refresh(warehouse)
        
        response = client.delete(f"/api/warehouses/{warehouse.id}", headers=auth_headers)
        
        assert response.status_code == 200
        
        deleted = db.query(Warehouse).filter(Warehouse.id == warehouse.id).first()
        assert deleted is None
