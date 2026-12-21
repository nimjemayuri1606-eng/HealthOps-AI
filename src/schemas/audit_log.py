from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict


class AuditLogCreate(BaseModel):
    actor: str
    action: str
    entity_type: str
    entity_id: int | None = None
    details: dict[str, Any] | None = None


class AuditLogResponse(AuditLogCreate):
    log_id: int
    created_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)