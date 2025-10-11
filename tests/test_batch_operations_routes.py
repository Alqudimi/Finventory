import pytest
from io import BytesIO


class TestBatchOperationsRoutes:
    def test_import_products(self, client, auth_headers):
        csv_data = b"name,sku,price,cost,quantity\nProduct 1,SKU1,100,50,10\nProduct 2,SKU2,200,100,20"
        
        response = client.post(
            "/api/batch/products/import",
            headers=auth_headers,
            files={"file": ("products.csv", BytesIO(csv_data), "text/csv")}
        )
        
        assert response.status_code == 200, "Batch import should return 200"
    
    def test_import_customers(self, client, auth_headers):
        csv_data = b"name,email,phone\nCustomer 1,c1@test.com,123\nCustomer 2,c2@test.com,456"
        
        response = client.post(
            "/api/batch/customers/import",
            headers=auth_headers,
            files={"file": ("customers.csv", BytesIO(csv_data), "text/csv")}
        )
        
        assert response.status_code == 200, "Batch import should return 200"
    
    def test_import_suppliers(self, client, auth_headers):
        csv_data = b"name,email,phone\nSupplier 1,s1@test.com,789\nSupplier 2,s2@test.com,012"
        
        response = client.post(
            "/api/batch/suppliers/import",
            headers=auth_headers,
            files={"file": ("suppliers.csv", BytesIO(csv_data), "text/csv")}
        )
        
        assert response.status_code == 200, "Batch import should return 200"
    
    def test_import_invalid_file_format(self, client, auth_headers):
        invalid_data = b"not a valid csv format"
        
        response = client.post(
            "/api/batch/products/import",
            headers=auth_headers,
            files={"file": ("invalid.txt", BytesIO(invalid_data), "text/plain")}
        )
        
        assert response.status_code == 400, "Invalid file format should return 400"
    
    def test_batch_operations_unauthorized(self, client):
        csv_data = b"name,sku,price\nProduct,SKU1,100"
        response = client.post(
            "/api/batch/products/import",
            files={"file": ("products.csv", BytesIO(csv_data), "text/csv")}
        )
        assert response.status_code == 401
