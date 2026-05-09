import uuid

from sqlalchemy import Boolean, Column, Float, String
from sqlalchemy.orm import relationship

from app.extensions import db
from app.models._base import FlexUuid as UUID
from app.models._base import SoftDeleteMixin, TimestampMixin
from app.models.role import user_roles


class User(db.Model, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False)
    phone = Column(String(32), nullable=True)
    avatar_url = Column(String(512), nullable=True)
    skill_level = Column(Float, nullable=True, default=1.0)
    lat = Column(Float, nullable=True)
    lng = Column(Float, nullable=True)
    is_active = Column(Boolean, nullable=False, default=True)

    roles = relationship("Role", secondary=user_roles, lazy="joined")
