from sqlalchemy.sql import func
from sqlalchemy import ForeignKey, DateTime, Column, Integer
from app.database import Base

class UserBadge(Base):
    __tablename__ = 'userBadges'
    id = Column(Integer, primary_key=True)
    user = Column(Integer, ForeignKey('users.id'), nullable=False)
    badge = Column(Integer, ForeignKey('badges.id'), nullable=False)
    createdAt = Column(DateTime(timezone=True), server_default=func.now())
    updatedAt = Column(DateTime(timezone=True), onupdate=func.now())
