import uuid

from sqlalchemy import Column, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from app.extensions import db
from app.models._base import FlexUuid as UUID
from app.models._base import SoftDeleteMixin, TimestampMixin


class Team(db.Model, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "teams"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False, unique=True)
    sport_id = Column(Integer, ForeignKey("sports.id"), nullable=False)
    captain_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    skill_level = Column(Float, nullable=True, default=1.0)
    description = Column(Text, nullable=True)

    members = relationship("TeamMember", backref="team", lazy="dynamic")
