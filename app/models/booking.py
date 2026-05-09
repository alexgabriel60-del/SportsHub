import uuid

from sqlalchemy import CheckConstraint, Column, DateTime, ForeignKey, Numeric, String

from app.extensions import db
from app.models._base import FlexUuid as UUID
from app.models._base import TimestampMixin


class Booking(db.Model, TimestampMixin):
    __tablename__ = "bookings"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    field_id = Column(UUID(as_uuid=True), ForeignKey("fields.id"), nullable=False, index=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    start_at = Column(DateTime(timezone=True), nullable=False)
    end_at = Column(DateTime(timezone=True), nullable=False)
    status = Column(String(16), nullable=False, default="confirmed")
    price_total = Column(Numeric(10, 2), nullable=False, default=0)
    match_id = Column(UUID(as_uuid=True), ForeignKey("matches.id"), nullable=True)
    created_by_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    updated_by_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)

    __table_args__ = (
        CheckConstraint("start_at < end_at", name="ck_bookings_time_order"),
    )
