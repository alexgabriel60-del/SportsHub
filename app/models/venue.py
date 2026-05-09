import uuid

from sqlalchemy import Column, Float, ForeignKey, String, Text

from app.extensions import db
from app.models._base import FlexUuid as UUID
from app.models._base import SoftDeleteMixin, TimestampMixin


class Venue(db.Model, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "venues"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    address = Column(String(512), nullable=False)
    lat = Column(Float, nullable=True)
    lng = Column(Float, nullable=True)
    owner_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    description = Column(Text, nullable=True)
    created_by_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    updated_by_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
