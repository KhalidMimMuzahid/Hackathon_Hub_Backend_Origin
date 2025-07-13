import uuid
import enum
from sqlalchemy import (
    Column, String, Enum, Integer, Boolean,
    ForeignKey, DateTime
)
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.database import Base

# Enums
class SubmissionStatusEnum(str, enum.Enum):
    started = "started"
    pending = "pending"
    approved = "approved"
    rejected = "rejected"

class SubmittedViaEnum(str, enum.Enum):
    user = "user"
    team = "team"

class SubmissionForProject(Base):
    __tablename__ = "submissionForProjects"

    id = Column(Integer, primary_key=True, index=True)
    project = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)

    user = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=True)
    # team = Column(Integer, ForeignKey("teams.id", ondelete="CASCADE"), nullable=True)

    submittedVia = Column(Enum(SubmittedViaEnum), nullable=False)
    submittedByUserId = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)

    comment = Column(String, nullable=True)
    status = Column(Enum(SubmissionStatusEnum), default=SubmissionStatusEnum.started, nullable=False)

    point = Column(Integer, nullable=True)
    lateSubmission = Column(Boolean, default=False)

    createdAt = Column(DateTime(timezone=True), server_default=func.now())
    updatedAt = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    # project = relationship("Project")
    # user = relationship("User", foreign_keys=[user_id])
    # team = relationship("Team")
    # submitted_by_user = relationship("User", foreign_keys=[submitted_by_user_id])
