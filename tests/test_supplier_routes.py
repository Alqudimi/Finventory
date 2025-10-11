import pytest
from backend.models import Supplier


class TestSupplierRoutes:
    def test_create_supplier(self, client, auth_headers):
        response = client.post(
            "/api/suppliers/",
            headers=auth_headers,
            json={
                "name": "Test Supplier",
                "email": "supplier@test.com",
                "phone": "1234567890",
                "address": "123 Supplier St"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Test Supplier"
        assert data["email"] == "supplier@test.com"
    
    def test_get_suppliers(self, client, db, auth_headers):
        suppliers = [
            Supplier(name="Supplier 1", email="s1@test.com"),
            Supplier(name="Supplier 2", email="s2@test.com")
        ]
        db.add_all(suppliers)
        db.commit()
        
        response = client.get("/api/suppliers/", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 2
    
    def test_get_supplier_by_id(self, client, db, auth_headers):
        supplier = Supplier(name="Test Supplier", email="test@test.com")
        db.add(supplier)
        db.commit()
        db.refresh(supplier)
        
        response = client.get(f"/api/suppliers/{supplier.id}", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == supplier.id
        assert data["name"] == "Test Supplier"
    
    def test_update_supplier(self, client, db, auth_headers):
        supplier = Supplier(name="Old Name", email="old@test.com")
        db.add(supplier)
        db.commit()
        db.refresh(supplier)
        
        response = client.put(
            f"/api/suppliers/{supplier.id}",
            headers=auth_headers,
            json={
                "name": "New Name",
                "email": "new@test.com",
                "phone": "0987654321",
                "address": "456 New St"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "New Name"
        assert data["email"] == "new@test.com"
    
    def test_delete_supplier(self, client, db, auth_headers):
        supplier = Supplier(name="To Delete", email="delete@test.com")
        db.add(supplier)
        db.commit()
        db.refresh(supplier)
        
        response = client.delete(f"/api/suppliers/{supplier.id}", headers=auth_headers)
        
        assert response.status_code == 200
        
        deleted = db.query(Supplier).filter(Supplier.id == supplier.id).first()
        assert deleted is None
