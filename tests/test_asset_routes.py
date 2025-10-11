import pytest
from datetime import datetime
from backend.models import FixedAsset, AssetStatus


class TestAssetRoutes:
    def test_create_asset(self, client, auth_headers):
        response = client.post(
            "/api/assets/",
            headers=auth_headers,
            json={
                "name": "Office Equipment",
                "asset_tag": "ASSET-001",
                "category": "Equipment",
                "purchase_date": datetime.utcnow().isoformat(),
                "purchase_price": 5000.00,
                "current_value": 5000.00,
                "depreciation_rate": 10.0,
                "status": "ACTIVE"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Office Equipment"
        assert data["asset_tag"] == "ASSET-001"
    
    def test_create_asset_unauthorized(self, client):
        response = client.post(
            "/api/assets/",
            json={"name": "Unauthorized Asset", "asset_tag": "UNAUTH-001"}
        )
        assert response.status_code == 401
    
    def test_get_assets(self, client, db, auth_headers):
        assets = [
            FixedAsset(name="Asset 1", asset_tag="A1", category="Equipment", 
                      purchase_date=datetime.utcnow(), purchase_price=1000, 
                      current_value=1000, depreciation_rate=10, status=AssetStatus.ACTIVE),
            FixedAsset(name="Asset 2", asset_tag="A2", category="Furniture",
                      purchase_date=datetime.utcnow(), purchase_price=2000,
                      current_value=2000, depreciation_rate=15, status=AssetStatus.ACTIVE)
        ]
        db.add_all(assets)
        db.commit()
        
        response = client.get("/api/assets/", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 2
    
    def test_update_asset_status(self, client, db, auth_headers):
        asset = FixedAsset(
            name="Test Asset", asset_tag="TEST-001", category="Equipment",
            purchase_date=datetime.utcnow(), purchase_price=5000,
            current_value=5000, depreciation_rate=10, status=AssetStatus.ACTIVE
        )
        db.add(asset)
        db.commit()
        db.refresh(asset)
        
        response = client.patch(
            f"/api/assets/{asset.id}/status",
            headers=auth_headers,
            json={"status": "DISPOSED"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "DISPOSED"
