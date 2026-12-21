import logging

from sqlalchemy.exc import SQLAlchemyError

from src.database.connection import SessionLocal
from src.services.audit_log_service import AuditLogService

logger = logging.getLogger(__name__)


def serialize_audit_log(log):
    return {
        "log_id": log.log_id,
        "actor": log.actor,
        "action": log.action,
        "entity_type": log.entity_type,
        "entity_id": log.entity_id,
        "details": log.details,
        "created_at": (
            log.created_at.isoformat()
            if log.created_at else None
        )
    }


def register_audit_tools(mcp):

    @mcp.tool()
    def get_audit_log(log_id: int) -> dict:
        """
        Retrieve an audit log using its unique log ID.

        Args:
            log_id: Unique audit log identification number.
        """

        if log_id <= 0:
            return {
                "success": False,
                "message": "Log ID must be greater than zero."
            }

        db = SessionLocal()

        try:
            log = AuditLogService.get_log_by_id(db, log_id)

            if not log:
                return {
                    "success": False,
                    "message": "Audit log not found."
                }

            return {
                "success": True,
                "audit_log": serialize_audit_log(log)
            }

        except SQLAlchemyError:
            logger.exception("Database error while retrieving audit log.")

            return {
                "success": False,
                "message": "Unable to retrieve audit log."
            }

        finally:
            db.close()

    @mcp.tool()
    def get_all_audit_logs() -> dict:
        """
        Retrieve all audit logs in newest-first order.
        """

        db = SessionLocal()

        try:
            logs = AuditLogService.get_all_logs(db)

            records = [
                serialize_audit_log(log)
                for log in logs
            ]

            return {
                "success": True,
                "total_logs": len(records),
                "audit_logs": records
            }

        except SQLAlchemyError:
            logger.exception("Database error while retrieving audit logs.")

            return {
                "success": False,
                "message": "Unable to retrieve audit logs."
            }

        finally:
            db.close()

    @mcp.tool()
    def get_entity_audit_logs(
        entity_type: str,
        entity_id: int
    ) -> dict:
        """
        Retrieve audit history for a particular entity.

        Example:
            entity_type = "Appointment"
            entity_id = 7

        Args:
            entity_type: Type of entity, such as Appointment.
            entity_id: Unique ID of the entity.
        """

        if not entity_type or not entity_type.strip():
            return {
                "success": False,
                "message": "Entity type cannot be empty."
            }

        if entity_id <= 0:
            return {
                "success": False,
                "message": "Entity ID must be greater than zero."
            }

        db = SessionLocal()

        try:
            logs = AuditLogService.get_logs_by_entity(
                db,
                entity_type.strip(),
                entity_id
            )

            records = [
                serialize_audit_log(log)
                for log in logs
            ]

            return {
                "success": True,
                "entity_type": entity_type.strip(),
                "entity_id": entity_id,
                "total_logs": len(records),
                "audit_logs": records
            }

        except SQLAlchemyError:
            logger.exception(
                "Database error while retrieving entity audit logs."
            )

            return {
                "success": False,
                "message": "Unable to retrieve entity audit history."
            }

        finally:
            db.close()