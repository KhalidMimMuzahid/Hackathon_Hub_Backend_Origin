from sqlalchemy import (
    Column, String, Enum, ForeignKey, Integer, Boolean, Table, DateTime
)
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base
import enum

# Enum for submission via
class SubmittedViaEnum(str, enum.Enum):
    user = "user"
    team = "team"

# Enum for status
class SubmissionStatusEnum(str, enum.Enum):
    started = "started"
    pending = "pending"
    approved = "approved"
    rejected = "rejected"

class SubmissionForModule(Base):
    __tablename__ = "submissionForModules"

    id = Column(Integer, primary_key=True, index=True)
    module = Column(Integer, ForeignKey("modules.id", ondelete="CASCADE"), nullable=False)
    project = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)


    user = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=True)
    # team = Column(Integer, ForeignKey("teams.id", ondelete="CASCADE"), nullable=True)

    submittedVia = Column(Enum(SubmittedViaEnum), nullable=False)
    submittedByUserId = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)

    comment = Column(String, nullable=True)
    status = Column(Enum(SubmissionStatusEnum), default=SubmissionStatusEnum.started, nullable=False)

    startedByUserId = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=False)
    point = Column(Integer, nullable=True)

    lateSubmission = Column(Boolean, default=False)

    createdAt = Column(DateTime(timezone=True), server_default=func.now())
    updatedAt = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    project_rel = relationship("Project", foreign_keys=[project])
    module_rel = relationship("Module", foreign_keys=[module])
    user_rel = relationship("User", foreign_keys=[user])
    submitted_by_user = relationship("User", foreign_keys=[submittedByUserId])
    started_by_user = relationship("User", foreign_keys=[startedByUserId])
    pointTransactions = relationship("PointTransaction", back_populates="submissionForModule")
