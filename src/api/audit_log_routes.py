from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from src.database.connection import get_db
from src.services.audit_log_service import AuditLogService
from src.schemas.audit_log import AuditLogResponse


router = APIRouter(
    prefix="/audit-logs",
    tags=["Audit Logs"]
)


@router.get(
    "/",
    response_model=list[AuditLogResponse]
)
def get_all_audit_logs(db: Session = Depends(get_db)):

    return AuditLogService.get_all_logs(db)


@router.get(
    "/{log_id}",
    response_model=AuditLogResponse
)
def get_audit_log(
    log_id: int,
    db: Session = Depends(get_db)
):

    log = AuditLogService.get_log_by_id(db, log_id)

    if not log:
        raise HTTPException(
            status_code=404,
            detail="Audit log not found"
        )

    return log