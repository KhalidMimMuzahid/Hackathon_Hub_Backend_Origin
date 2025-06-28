from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from app.database import Base

class PredefinedInterestCategory(Base):
    __tablename__ = 'predefinedInterestCategories'
    id = Column(Integer, primary_key=True)
    title = Column(String(50), nullable=False)
    createdByUser = Column(Integer, ForeignKey('users.id'), nullable=False)
    createdAt = Column(DateTime(timezone=True), server_default=func.now())
    updatedAt = Column(DateTime(timezone=True), onupdate=func.now())
