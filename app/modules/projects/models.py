from sqlalchemy import (
    Column, Integer, String, Text, Enum, DateTime
)
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func
from sqlalchemy.orm import declarative_base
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

    def __repr__(self):
        return f"<Project id={self.id} title={self.title}>"
