import uuid as _uuid
from datetime import UTC, datetime

from sqlalchemy import Column, DateTime
from sqlalchemy import Uuid as _Uuid
from sqlalchemy.orm import declared_attr


def _utcnow():
    return datetime.now(UTC)


class FlexUuid(_Uuid):
    """Dialect-agnostic UUID that accepts both uuid.UUID objects and UUID strings."""

    def bind_processor(self, dialect):
        parent = super().bind_processor(dialect)
        if parent is None:
            return None

        def process(value):
            if value is not None and isinstance(value, str):
                value = _uuid.UUID(value)
            return parent(value)

        return process


class TimestampMixin:
    @declared_attr
    def created_at(cls):
        return Column(DateTime(timezone=True), nullable=False, default=_utcnow)

    @declared_attr
    def updated_at(cls):
        return Column(
            DateTime(timezone=True), nullable=False, default=_utcnow, onupdate=_utcnow
        )


class SoftDeleteMixin:
    deleted_at = Column(DateTime(timezone=True), nullable=True, default=None)

    @property
    def is_deleted(self) -> bool:
        return self.deleted_at is not None

    def soft_delete(self):
        self.deleted_at = _utcnow()
