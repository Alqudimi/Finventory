import pytest
from backend.models import TaxRate


class TestTaxRoutes:
    def test_create_tax_rate(self, client, auth_headers):
        response = client.post(
            "/api/taxes/",
            headers=auth_headers,
            json={
                "name": "VAT",
                "code": "VAT20",
                "rate": 20.0,
                "is_active": True
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "VAT"
        assert data["rate"] == 20.0
    
    def test_get_tax_rates(self, client, db, auth_headers):
        taxes = [
            TaxRate(name="VAT", code="VAT20", rate=20.0, is_active=True),
            TaxRate(name="GST", code="GST15", rate=15.0, is_active=True)
        ]
        db.add_all(taxes)
        db.commit()
        
        response = client.get("/api/taxes/", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 2
    
    def test_get_tax_rate_by_id(self, client, db, auth_headers):
        tax = TaxRate(name="Sales Tax", code="ST10", rate=10.0, is_active=True)
        db.add(tax)
        db.commit()
        db.refresh(tax)
        
        response = client.get(f"/api/taxes/{tax.id}", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == tax.id
        assert data["rate"] == 10.0
    
    def test_update_tax_rate(self, client, db, auth_headers):
        tax = TaxRate(name="Old Tax", code="OLD10", rate=10.0, is_active=True)
        db.add(tax)
        db.commit()
        db.refresh(tax)
        
        response = client.put(
            f"/api/taxes/{tax.id}",
            headers=auth_headers,
            json={
                "name": "Updated Tax",
                "code": "UPD15",
                "rate": 15.0,
                "is_active": True
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Updated Tax"
        assert data["rate"] == 15.0
    
    def test_delete_tax_rate(self, client, db, auth_headers):
        tax = TaxRate(name="To Delete", code="DEL5", rate=5.0, is_active=True)
        db.add(tax)
        db.commit()
        db.refresh(tax)
        
        response = client.delete(f"/api/taxes/{tax.id}", headers=auth_headers)
        
        assert response.status_code == 200
        
        deleted = db.query(TaxRate).filter(TaxRate.id == tax.id).first()
        assert deleted is None
