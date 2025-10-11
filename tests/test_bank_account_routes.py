import pytest
from datetime import datetime
from backend.models import BankAccount, AccountType, BankReconciliation


class TestBankAccountRoutes:
    def test_create_bank_account(self, client, auth_headers):
        response = client.post(
            "/api/bank-accounts/",
            headers=auth_headers,
            json={
                "account_name": "Business Checking",
                "account_number": "1234567890",
                "bank_name": "Test Bank",
                "account_type": "CHECKING",
                "balance": 10000.00
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["account_name"] == "Business Checking"
        assert data["balance"] == 10000.00
    
    def test_create_bank_account_unauthorized(self, client):
        response = client.post(
            "/api/bank-accounts/",
            json={"account_name": "Unauthorized", "account_number": "123"}
        )
        assert response.status_code == 401
    
    def test_get_bank_accounts(self, client, db, auth_headers):
        accounts = [
            BankAccount(account_name="Checking", account_number="123", bank_name="Bank A",
                       account_type=AccountType.CHECKING, balance=5000),
            BankAccount(account_name="Savings", account_number="456", bank_name="Bank B",
                       account_type=AccountType.SAVINGS, balance=10000)
        ]
        db.add_all(accounts)
        db.commit()
        
        response = client.get("/api/bank-accounts/", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 2
    
    def test_create_reconciliation(self, client, db, auth_headers):
        account = BankAccount(
            account_name="Test Account", account_number="999",
            bank_name="Test Bank", account_type=AccountType.CHECKING,
            balance=5000
        )
        db.add(account)
        db.commit()
        db.refresh(account)
        
        response = client.post(
            f"/api/bank-accounts/{account.id}/reconciliations",
            headers=auth_headers,
            json={
                "reconciliation_date": datetime.utcnow().isoformat(),
                "statement_balance": 5200.00,
                "book_balance": 5000.00,
                "difference": 200.00,
                "is_reconciled": False
            }
        )
        
        assert response.status_code == 200
