import pytest
from backend.models import Customer


class TestCustomerRoutes:
    def test_create_customer(self, client, auth_headers):
        response = client.post(
            "/api/customers/",
            headers=auth_headers,
            json={
                "name": "Test Customer",
                "email": "customer@test.com",
                "phone": "1234567890",
                "address": "123 Test St"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Test Customer"
        assert data["email"] == "customer@test.com"
    
    def test_get_customers(self, client, db, auth_headers):
        customer1 = Customer(name="Customer 1", email="c1@test.com")
        customer2 = Customer(name="Customer 2", email="c2@test.com")
        db.add_all([customer1, customer2])
        db.commit()
        
        response = client.get("/api/customers/", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 2
    
    def test_get_customer_by_id(self, client, db, auth_headers):
        customer = Customer(name="Test Customer", email="test@test.com")
        db.add(customer)
        db.commit()
        db.refresh(customer)
        
        response = client.get(f"/api/customers/{customer.id}", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == customer.id
        assert data["name"] == "Test Customer"
    
    def test_update_customer(self, client, db, auth_headers):
        customer = Customer(name="Old Name", email="old@test.com")
        db.add(customer)
        db.commit()
        db.refresh(customer)
        
        response = client.put(
            f"/api/customers/{customer.id}",
            headers=auth_headers,
            json={
                "name": "New Name",
                "email": "new@test.com",
                "phone": "9876543210",
                "address": "456 New St"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "New Name"
        assert data["email"] == "new@test.com"
    
    def test_delete_customer(self, client, db, auth_headers):
        customer = Customer(name="To Delete", email="delete@test.com")
        db.add(customer)
        db.commit()
        db.refresh(customer)
        
        response = client.delete(f"/api/customers/{customer.id}", headers=auth_headers)
        
        assert response.status_code == 200
        
        deleted = db.query(Customer).filter(Customer.id == customer.id).first()
        assert deleted is None
    
    def test_create_customer_without_auth(self, client):
        response = client.post(
            "/api/customers/",
            json={"name": "Test", "email": "test@test.com"}
        )
        
        assert response.status_code == 401
