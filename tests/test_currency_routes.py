import pytest
from backend.models import Currency


class TestCurrencyRoutes:
    def test_create_currency(self, client, auth_headers):
        response = client.post(
            "/api/currencies/",
            headers=auth_headers,
            json={
                "code": "USD",
                "name": "US Dollar",
                "symbol": "$",
                "exchange_rate": 1.0,
                "is_active": True
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["code"] == "USD"
        assert data["symbol"] == "$"
    
    def test_create_currency_unauthorized(self, client):
        response = client.post(
            "/api/currencies/",
            json={"code": "EUR", "name": "Euro"}
        )
        assert response.status_code == 401
    
    def test_get_currencies(self, client, db, auth_headers):
        currencies = [
            Currency(code="USD", name="US Dollar", symbol="$", exchange_rate=1.0, is_active=True),
            Currency(code="EUR", name="Euro", symbol="€", exchange_rate=0.85, is_active=True),
            Currency(code="GBP", name="British Pound", symbol="£", exchange_rate=0.73, is_active=True)
        ]
        db.add_all(currencies)
        db.commit()
        
        response = client.get("/api/currencies/", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 3
    
    def test_update_currency_rate(self, client, db, auth_headers):
        currency = Currency(
            code="EUR", name="Euro", symbol="€",
            exchange_rate=0.85, is_active=True
        )
        db.add(currency)
        db.commit()
        db.refresh(currency)
        
        response = client.put(
            f"/api/currencies/{currency.id}",
            headers=auth_headers,
            json={
                "code": "EUR",
                "name": "Euro",
                "symbol": "€",
                "exchange_rate": 0.90,
                "is_active": True
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["exchange_rate"] == 0.90
