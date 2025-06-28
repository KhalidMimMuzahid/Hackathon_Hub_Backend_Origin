from sqlalchemy.sql import func
from sqlalchemy import ForeignKey, DateTime, Column, Integer, String
from app.database import Base

class UserInterest(Base):
    __tablename__ = 'userInterests'
    id = Column(Integer, primary_key=True)
    user = Column(Integer, ForeignKey('users.id'), nullable=False)
    category = Column(String, nullable=False)
    title= Column(String, nullable=False)
    photoUrl= Column(String, nullable=True)
    createdAt = Column(DateTime(timezone=True), server_default=func.now())
    updatedAt = Column(DateTime(timezone=True), onupdate=func.now())
