from sqlalchemy import (
    Column, Integer, String, Text, Enum, ForeignKey, DateTime
)
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import relationship
import enum

Base = declarative_base()

# Enums
class ProjectPrivacy(enum.Enum):
    public = "public"
    private = "private"

class DifficultyLevel(enum.Enum):
    easy = "easy"
    medium = "medium"
    hard = "hard"

class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    photoUrl = Column(String(255), nullable=True)
    category = Column(String(100), nullable=False)
    supportEmail = Column(String(100), nullable=False)
    privacy = Column(Enum(ProjectPrivacy), nullable=False, default=ProjectPrivacy.public)
    difficultyLevel = Column(Enum(DifficultyLevel), nullable=False)
    points = Column(Integer, nullable=False, default=0)
    keywords = Column(ARRAY(String), default=[])
    notePinnedForModules = Column(Text, nullable=True)
    createdAt = Column(DateTime(timezone=True), server_default=func.now())
    updatedAt = Column(DateTime(timezone=True), onupdate=func.now())

    createdByUserId = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)

    # Relationship 
    createdBy = relationship("User", back_populates="projects")

    #Reverse Relationship
    modules = relationship("Module", back_populates="project", cascade="all, delete")
    achievements = relationship("Achievement", back_populates="project", cascade="all, delete")
    arrangement = relationship("Arrangement",back_populates="project",uselist=False,cascade="all, delete-orphan")
    configuration = relationship("Configuration", back_populates="project", uselist=False, cascade="all, delete-orphan")
    rewards = relationship("Reward", back_populates="project", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Project id={self.id} title={self.title}>"
