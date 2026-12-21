from sqlalchemy.orm import Session

from src.models.audit_log import AuditLog
from src.schemas.audit_log import AuditLogCreate


class AuditLogService:

    @staticmethod
    def create_log(db: Session, log_data: AuditLogCreate):

        audit_log = AuditLog(
            actor=log_data.actor,
            action=log_data.action,
            entity_type=log_data.entity_type,
            entity_id=log_data.entity_id,
            details=log_data.details
        )

        db.add(audit_log)
        db.commit()
        db.refresh(audit_log)

        return audit_log

    @staticmethod
    def get_log_by_id(db: Session, log_id: int):

        return db.query(AuditLog).filter(
            AuditLog.log_id == log_id
        ).first()

    @staticmethod
    def get_all_logs(db: Session):

        return db.query(AuditLog).order_by(
            AuditLog.created_at.desc()
        ).all()

    @staticmethod
    def get_logs_by_entity(
        db: Session,
        entity_type: str,
        entity_id: int
    ):

        return db.query(AuditLog).filter(
            AuditLog.entity_type == entity_type,
            AuditLog.entity_id == entity_id
        ).order_by(
            AuditLog.created_at.desc()
        ).all()