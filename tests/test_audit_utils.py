import pytest
from backend.utils.audit_logger import (
    log_audit,
    log_create,
    log_update,
    log_delete,
    log_export
)
from backend.models import AuditLog, AuditAction


class TestAuditLogging:
    def test_log_audit(self, db, admin_user):
        audit = log_audit(
            db=db,
            user_id=admin_user.id,
            action=AuditAction.CREATE,
            entity_type="Customer",
            entity_id=1,
            new_values={"name": "Test Customer"}
        )
        
        assert audit.id is not None
        assert audit.user_id == admin_user.id
        assert audit.action == AuditAction.CREATE
        assert audit.entity_type == "Customer"
    
    def test_log_create(self, db, admin_user):
        entity_data = {"name": "New Entity", "value": 100}
        audit = log_create(
            db=db,
            user_id=admin_user.id,
            entity_type="Product",
            entity_id=1,
            entity_data=entity_data
        )
        
        assert audit.action == AuditAction.CREATE
        assert audit.entity_type == "Product"
    
    def test_log_update(self, db, admin_user):
        old_data = {"name": "Old Name", "price": 50}
        new_data = {"name": "New Name", "price": 75}
        
        audit = log_update(
            db=db,
            user_id=admin_user.id,
            entity_type="Product",
            entity_id=1,
            old_data=old_data,
            new_data=new_data
        )
        
        assert audit.action == AuditAction.UPDATE
        assert audit.old_values is not None
        assert audit.new_values is not None
    
    def test_log_delete(self, db, admin_user):
        entity_data = {"name": "Deleted Entity"}
        
        audit = log_delete(
            db=db,
            user_id=admin_user.id,
            entity_type="Customer",
            entity_id=1,
            entity_data=entity_data
        )
        
        assert audit.action == AuditAction.DELETE
        assert audit.old_values is not None
    
    def test_log_export(self, db, admin_user):
        audit = log_export(
            db=db,
            user_id=admin_user.id,
            report_type="sales"
        )
        
        assert audit.action == AuditAction.EXPORT
        assert audit.entity_type == "sales_report"
    
    def test_audit_log_retrieval(self, db, admin_user):
        log_create(db, admin_user.id, "Test", 1, {"data": "test"})
        log_update(db, admin_user.id, "Test", 1, {"old": 1}, {"new": 2})
        
        logs = db.query(AuditLog).filter(AuditLog.user_id == admin_user.id).all()
        assert len(logs) >= 2
