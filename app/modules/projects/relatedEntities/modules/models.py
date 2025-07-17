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
    projectId = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)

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

    # Relationships 
    project = relationship("Project", back_populates="modules")
    r_03_achievements = relationship("Achievement", foreign_keys="Achievement.r_03_moduleId", back_populates="r_03_module", cascade="all, delete")
    r_06_achievements = relationship("Achievement", foreign_keys="Achievement.r_06_moduleId", back_populates="r_06_module", cascade="all, delete")

    #Reverse Relationship
    requirements = relationship("Requirement",back_populates="module",cascade="all, delete-orphan")
    submittals = relationship("Submittal", back_populates="module", cascade="all, delete-orphan")
    standard = relationship("Standard",back_populates="module",uselist=False,cascade="all, delete-orphan")
    pointTransactions = relationship("PointTransaction", back_populates="module")


    createdAt = Column(DateTime(timezone=True), server_default=func.now())
    updatedAt = Column(DateTime(timezone=True), onupdate=func.now())
