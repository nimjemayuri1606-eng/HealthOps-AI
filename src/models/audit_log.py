from sqlalchemy import Column, Integer, String, TIMESTAMP, JSON, text

from src.database.connection import Base


class AuditLog(Base):
    __tablename__ = "audit_logs"

    log_id = Column(
        Integer,
        primary_key=True,
        index=True,
        autoincrement=True
    )

    actor = Column(String(100), nullable=False)

    action = Column(String(100), nullable=False)

    entity_type = Column(String(100), nullable=False)

    entity_id = Column(Integer, nullable=True)

    details = Column(JSON, nullable=True)

    created_at = Column(
        TIMESTAMP,
        server_default=text("CURRENT_TIMESTAMP")
    )