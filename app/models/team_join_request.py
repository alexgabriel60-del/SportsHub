import uuid

from sqlalchemy import Column, DateTime, ForeignKey, String, Text

from app.extensions import db
from app.models._base import FlexUuid as UUID
from app.models._base import TimestampMixin


class TeamJoinRequest(db.Model, TimestampMixin):
    __tablename__ = "team_join_requests"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    team_id = Column(UUID(as_uuid=True), ForeignKey("teams.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    status = Column(String(16), nullable=False, default="pending")
    message = Column(Text, nullable=True)
    decided_at = Column(DateTime(timezone=True), nullable=True)
