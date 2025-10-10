from sqlalchemy.orm import Session
from backend.models import AuditLog, AuditAction
from typing import Optional
import json

def log_audit(
    db: Session,
    user_id: int,
    action: AuditAction,
    entity_type: str,
    entity_id: Optional[int] = None,
    old_values: Optional[dict] = None,
    new_values: Optional[dict] = None,
    ip_address: Optional[str] = None,
    user_agent: Optional[str] = None
):
    audit_log = AuditLog(
        user_id=user_id,
        action=action,
        entity_type=entity_type,
        entity_id=entity_id,
        old_values=json.dumps(old_values) if old_values else None,
        new_values=json.dumps(new_values) if new_values else None,
        ip_address=ip_address,
        user_agent=user_agent
    )
    db.add(audit_log)
    db.commit()
    return audit_log

def log_create(db: Session, user_id: int, entity_type: str, entity_id: int, entity_data: dict):
    return log_audit(
        db=db,
        user_id=user_id,
        action=AuditAction.CREATE,
        entity_type=entity_type,
        entity_id=entity_id,
        new_values=entity_data
    )

def log_update(db: Session, user_id: int, entity_type: str, entity_id: int, old_data: dict, new_data: dict):
    return log_audit(
        db=db,
        user_id=user_id,
        action=AuditAction.UPDATE,
        entity_type=entity_type,
        entity_id=entity_id,
        old_values=old_data,
        new_values=new_data
    )

def log_delete(db: Session, user_id: int, entity_type: str, entity_id: int, entity_data: dict):
    return log_audit(
        db=db,
        user_id=user_id,
        action=AuditAction.DELETE,
        entity_type=entity_type,
        entity_id=entity_id,
        old_values=entity_data
    )

def log_export(db: Session, user_id: int, report_type: str):
    return log_audit(
        db=db,
        user_id=user_id,
        action=AuditAction.EXPORT,
        entity_type=f"{report_type}_report",
    )
