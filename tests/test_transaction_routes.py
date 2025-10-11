import pytest
from datetime import datetime
from backend.models import Transaction, TransactionType, Customer, Supplier


class TestTransactionRoutes:
    def test_create_transaction(self, client, auth_headers):
        response = client.post(
            "/api/transactions/",
            headers=auth_headers,
            json={
                "type": "INCOME",
                "amount": 1000.00,
                "category": "Sales",
                "description": "Product sale",
                "transaction_date": datetime.utcnow().isoformat()
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["type"] == "INCOME"
        assert data["amount"] == 1000.00
    
    def test_create_transaction_with_customer(self, client, db, auth_headers):
        customer = Customer(name="Test Customer", email="test@test.com")
        db.add(customer)
        db.commit()
        db.refresh(customer)
        
        response = client.post(
            "/api/transactions/",
            headers=auth_headers,
            json={
                "type": "INCOME",
                "amount": 500.00,
                "category": "Sales",
                "description": "Customer payment",
                "transaction_date": datetime.utcnow().isoformat(),
                "customer_id": customer.id
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["customer_id"] == customer.id
    
    def test_create_transaction_with_supplier(self, client, db, auth_headers):
        supplier = Supplier(name="Test Supplier", email="supplier@test.com")
        db.add(supplier)
        db.commit()
        db.refresh(supplier)
        
        response = client.post(
            "/api/transactions/",
            headers=auth_headers,
            json={
                "type": "EXPENSE",
                "amount": 750.00,
                "category": "Purchases",
                "description": "Supplier payment",
                "transaction_date": datetime.utcnow().isoformat(),
                "supplier_id": supplier.id
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["supplier_id"] == supplier.id
    
    def test_get_transactions(self, client, db, auth_headers):
        transactions = [
            Transaction(type=TransactionType.INCOME, amount=100.00, category="Sales", 
                       description="Sale 1", transaction_date=datetime.utcnow()),
            Transaction(type=TransactionType.EXPENSE, amount=50.00, category="Office",
                       description="Expense 1", transaction_date=datetime.utcnow())
        ]
        db.add_all(transactions)
        db.commit()
        
        response = client.get("/api/transactions/", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 2
    
    def test_get_transaction_by_id(self, client, db, auth_headers):
        transaction = Transaction(
            type=TransactionType.INCOME,
            amount=250.00,
            category="Services",
            description="Service payment",
            transaction_date=datetime.utcnow()
        )
        db.add(transaction)
        db.commit()
        db.refresh(transaction)
        
        response = client.get(f"/api/transactions/{transaction.id}", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == transaction.id
    
    def test_update_transaction(self, client, db, auth_headers):
        transaction = Transaction(
            type=TransactionType.INCOME,
            amount=100.00,
            category="Sales",
            description="Original",
            transaction_date=datetime.utcnow()
        )
        db.add(transaction)
        db.commit()
        db.refresh(transaction)
        
        response = client.put(
            f"/api/transactions/{transaction.id}",
            headers=auth_headers,
            json={
                "type": "INCOME",
                "amount": 150.00,
                "category": "Sales",
                "description": "Updated",
                "transaction_date": datetime.utcnow().isoformat()
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["amount"] == 150.00
        assert data["description"] == "Updated"
    
    def test_delete_transaction(self, client, db, auth_headers):
        transaction = Transaction(
            type=TransactionType.EXPENSE,
            amount=75.00,
            category="Office",
            description="To delete",
            transaction_date=datetime.utcnow()
        )
        db.add(transaction)
        db.commit()
        db.refresh(transaction)
        
        response = client.delete(f"/api/transactions/{transaction.id}", headers=auth_headers)
        
        assert response.status_code == 200
        
        deleted = db.query(Transaction).filter(Transaction.id == transaction.id).first()
        assert deleted is None
