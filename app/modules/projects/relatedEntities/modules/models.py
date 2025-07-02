import uuid
from sqlalchemy import Column, String, Integer, Boolean, DateTime, Enum, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base
import enum


class ModuleCategory(str, enum.Enum):
    standard = "standard"
    quiz = "quiz"
    polls = "polls"


class Module(Base):
    __tablename__ = "modules"

    id = Column(Integer, primary_key=True, index=True)
    project = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)

    title = Column(String, nullable=False)
    description = Column(String, nullable=True)
    photo_url = Column(String, nullable=True)

    category = Column(Enum(ModuleCategory), nullable=False)
    points = Column(Integer, nullable=False)

    published_on = Column(DateTime(timezone=True), server_default=func.now())
    expired_on = Column(DateTime(timezone=True), nullable=True)

    module_no = Column(Integer, nullable=False)
    has_locked = Column(Boolean, default=False)
    message_to_show_after_completion = Column(String, nullable=True)

    # Optional: Establish a relationship if needed
    project = relationship("Project", back_populates="modules")  # Make sure Project model has `modules = relationship(...)`
    
    createdAt = Column(DateTime(timezone=True), server_default=func.now())
    updatedAt = Column(DateTime(timezone=True), onupdate=func.now())
