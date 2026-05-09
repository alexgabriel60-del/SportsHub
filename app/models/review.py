import uuid

from sqlalchemy import CheckConstraint, Column, ForeignKey, Integer, String

from app.extensions import db
from app.models._base import FlexUuid as UUID
from app.models._base import SoftDeleteMixin, TimestampMixin


class Review(db.Model, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "reviews"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    reviewer_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    target_user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    target_venue_id = Column(UUID(as_uuid=True), ForeignKey("venues.id"), nullable=True)
    match_id = Column(UUID(as_uuid=True), ForeignKey("matches.id"), nullable=True)
    rating = Column(Integer, nullable=False)
    comment = Column(String(2000), nullable=True)

    __table_args__ = (
        CheckConstraint(
            "(target_user_id IS NULL) <> (target_venue_id IS NULL)",
            name="ck_reviews_one_target",
        ),
        CheckConstraint("rating BETWEEN 1 AND 5", name="ck_reviews_rating_range"),
    )
