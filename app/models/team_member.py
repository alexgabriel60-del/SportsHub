from datetime import UTC, datetime

from sqlalchemy import Column, DateTime, ForeignKey, String, UniqueConstraint

from app.extensions import db
from app.models._base import FlexUuid as UUID


class TeamMember(db.Model):
    __tablename__ = "team_members"

    team_id = Column(UUID(as_uuid=True), ForeignKey("teams.id", ondelete="CASCADE"), primary_key=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    joined_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(UTC))
    role_in_team = Column(String(32), nullable=False, default="member")

    __table_args__ = (
        UniqueConstraint("team_id", "user_id", name="uq_team_members"),
    )
