import uuid

from sqlalchemy import Boolean, CheckConstraint, Column, ForeignKey, SmallInteger, Time

from app.extensions import db
from app.models._base import FlexUuid as UUID
from app.models._base import TimestampMixin


class FieldSlot(db.Model, TimestampMixin):
    __tablename__ = "field_slots"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    field_id = Column(UUID(as_uuid=True), ForeignKey("fields.id", ondelete="CASCADE"), nullable=False, index=True)
    day_of_week = Column(SmallInteger, nullable=False)
    start_time = Column(Time, nullable=False)
    end_time = Column(Time, nullable=False)
    is_active = Column(Boolean, nullable=False, default=True)

    __table_args__ = (
        CheckConstraint("start_time < end_time", name="ck_field_slots_time_order"),
    )
