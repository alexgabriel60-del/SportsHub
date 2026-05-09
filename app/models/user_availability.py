from sqlalchemy import BigInteger, Column, ForeignKey, SmallInteger, Time, UniqueConstraint

from app.extensions import db
from app.models._base import FlexUuid as UUID


class UserAvailability(db.Model):
    __tablename__ = "user_availability"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    day_of_week = Column(SmallInteger, nullable=False)
    start_time = Column(Time, nullable=False)
    end_time = Column(Time, nullable=False)

    __table_args__ = (
        UniqueConstraint("user_id", "day_of_week", "start_time", name="uq_user_availability"),
    )
