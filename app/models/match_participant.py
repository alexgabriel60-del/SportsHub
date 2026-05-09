from datetime import UTC, datetime

from sqlalchemy import Boolean, Column, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship

from app.extensions import db
from app.models._base import FlexUuid as UUID


class MatchParticipant(db.Model):
    __tablename__ = "match_participants"

    match_id = Column(UUID(as_uuid=True), ForeignKey("matches.id", ondelete="CASCADE"), primary_key=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    team_id = Column(UUID(as_uuid=True), ForeignKey("teams.id"), nullable=True)
    joined_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(UTC))
    attended = Column(Boolean, nullable=False, default=False)

    user = relationship("User", foreign_keys=[user_id])

    __table_args__ = (
        UniqueConstraint("match_id", "user_id", name="uq_match_participants"),
    )
