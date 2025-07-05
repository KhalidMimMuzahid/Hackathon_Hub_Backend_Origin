from sqlalchemy import (
    Column, Integer, String, ForeignKey, DateTime
)
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base

class PredefinedProjectCategory(Base):
    __tablename__ = 'predefinedProjectCategories'
    id = Column(Integer, primary_key=True)
    title = Column(String(50), nullable=False, unique=True)
    createdByUserId = Column(Integer, ForeignKey("users.id"), nullable=False)
    # One-way relationship to User
    createdBy = relationship("User", lazy="joined")
    
    createdAt = Column(DateTime(timezone=True), server_default=func.now())
    updatedAt = Column(DateTime(timezone=True), onupdate=func.now())

