import uuid

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from app.extensions import db
from app.models._base import FlexUuid as UUID
from app.models._base import TimestampMixin


class Match(db.Model, TimestampMixin):
    __tablename__ = "matches"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    sport_id = Column(Integer, ForeignKey("sports.id"), nullable=False)
    field_id = Column(UUID(as_uuid=True), ForeignKey("fields.id"), nullable=True)
    scheduled_at = Column(DateTime(timezone=True), nullable=False)
    duration_minutes = Column(Integer, nullable=False, default=90)
    status = Column(String(16), nullable=False, default="scheduled")
    match_type = Column(String(16), nullable=False, default="casual")
    max_players = Column(Integer, nullable=False, default=22)
    created_by_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    updated_by_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)

    participants = relationship("MatchParticipant", backref="match", lazy="joined")
    field = relationship("Field", foreign_keys=[field_id])
