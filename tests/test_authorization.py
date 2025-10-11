import pytest
from backend.models.user import UserRole


class TestRoleBasedAccess:
    def test_admin_can_access_all_routes(self, client, auth_headers):
        routes = [
            "/api/customers/",
            "/api/suppliers/",
            "/api/products/",
            "/api/invoices/",
            "/api/transactions/",
            "/api/dashboard/metrics"
        ]
        
        for route in routes:
            response = client.get(route, headers=auth_headers)
            assert response.status_code == 200, f"Admin should access {route}"
    
    def test_unauthenticated_access_denied(self, client):
        protected_routes = [
            "/api/customers/",
            "/api/suppliers/",
            "/api/products/",
            "/api/invoices/",
            "/api/transactions/",
            "/api/payments/",
            "/api/dashboard/metrics"
        ]
        
        for route in protected_routes:
            response = client.get(route)
            assert response.status_code == 401, f"Unauthenticated access to {route} should be denied"
    
    def test_post_requires_authentication(self, client):
        post_routes = [
            ("/api/customers/", {"name": "Test", "email": "test@test.com"}),
            ("/api/products/", {"name": "Test", "sku": "SKU1", "price": 100, "cost": 50, "quantity": 10}),
            ("/api/transactions/", {"type": "INCOME", "amount": 100, "category": "Sales"})
        ]
        
        for route, data in post_routes:
            response = client.post(route, json=data)
            assert response.status_code == 401, f"Unauthenticated POST to {route} should be denied"


class TestValidationErrors:
    def test_create_customer_missing_fields(self, client, auth_headers):
        response = client.post(
            "/api/customers/",
            headers=auth_headers,
            json={}
        )
        assert response.status_code == 422, "Missing required fields should return 422"
    
    def test_create_product_invalid_price(self, client, auth_headers):
        response = client.post(
            "/api/products/",
            headers=auth_headers,
            json={
                "name": "Test Product",
                "sku": "SKU-001",
                "price": -10.00,
                "cost": 5.00,
                "quantity": 10
            }
        )
        assert response.status_code == 422, "Invalid price should return 422"
    
    def test_create_invoice_without_customer(self, client, auth_headers):
        response = client.post(
            "/api/invoices/",
            headers=auth_headers,
            json={
                "status": "DRAFT",
                "items": []
            }
        )
        assert response.status_code == 422, "Invoice without customer should return 422"


class TestErrorHandling:
    def test_get_nonexistent_customer(self, client, auth_headers):
        response = client.get("/api/customers/99999", headers=auth_headers)
        assert response.status_code == 404
    
    def test_update_nonexistent_product(self, client, auth_headers):
        response = client.put(
            "/api/products/99999",
            headers=auth_headers,
            json={"name": "Updated"}
        )
        assert response.status_code == 404
    
    def test_delete_nonexistent_supplier(self, client, auth_headers):
        response = client.delete("/api/suppliers/99999", headers=auth_headers)
        assert response.status_code == 404
