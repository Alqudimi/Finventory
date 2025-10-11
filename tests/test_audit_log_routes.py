import pytest
from backend.models import AuditLog, AuditAction


class TestAuditLogRoutes:
    def test_get_audit_logs(self, client, db, admin_user, auth_headers):
        logs = [
            AuditLog(user_id=admin_user.id, action=AuditAction.CREATE,
                    entity_type="Customer", entity_id=1),
            AuditLog(user_id=admin_user.id, action=AuditAction.UPDATE,
                    entity_type="Product", entity_id=2)
        ]
        db.add_all(logs)
        db.commit()
        
        response = client.get("/api/audit-logs/", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 2
    
    def test_get_audit_logs_by_user(self, client, db, admin_user, auth_headers):
        logs = [
            AuditLog(user_id=admin_user.id, action=AuditAction.LOGIN,
                    entity_type="User", entity_id=admin_user.id)
        ]
        db.add_all(logs)
        db.commit()
        
        response = client.get(f"/api/audit-logs/user/{admin_user.id}", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
    
    def test_get_audit_logs_by_entity(self, client, db, admin_user, auth_headers):
        logs = [
            AuditLog(user_id=admin_user.id, action=AuditAction.UPDATE,
                    entity_type="Customer", entity_id=1)
        ]
        db.add_all(logs)
        db.commit()
        
        response = client.get("/api/audit-logs/entity/Customer/1", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
    
    def test_audit_logs_unauthorized(self, client):
        response = client.get("/api/audit-logs/")
        assert response.status_code == 401
