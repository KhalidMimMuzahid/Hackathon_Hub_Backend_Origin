import uuid
from sqlalchemy import (
    Column, String, Enum, ForeignKey, Integer, Boolean, Table
)
from sqlalchemy.dialects.postgresql import UUID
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

    startedByUserId = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=False)
    point = Column(Integer, nullable=True)

    lateSubmission = Column(Boolean, default=False)

    # Relationships
    # project = relationship("Project")
    # module = relationship("Module")
    # user = relationship("User", foreign_keys=[user_id])
    # team = relationship("Team")
    # submitted_by_user = relationship("User", foreign_keys=[submitted_by_user_id])
    # started_by_user = relationship("User", foreign_keys=[started_by_user_id])
