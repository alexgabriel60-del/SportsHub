from sqlalchemy import Column, Integer, String

from app.extensions import db


class Sport(db.Model):
    __tablename__ = "sports"
    id = Column(Integer, primary_key=True)
    name = Column(String(64), unique=True, nullable=False)
    icon_url = Column(String(512), nullable=True)
    default_team_size = Column(Integer, nullable=False, default=11)
