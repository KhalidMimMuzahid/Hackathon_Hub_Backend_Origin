import uuid
from sqlalchemy import Column, String, Enum, ForeignKey, Integer, Boolean
from app.database import Base
import enum

class SubmissionStatusEnum(str, enum.Enum):
    started = "started"
    submitted = "submitted"
    completed = "completed"
    graded = "graded"
    failed = "failed"

class SubmittedViaEnum(str, enum.Enum):
    user = "user"
    team = "team"

class SubmissionForSubmittal(Base):
    __tablename__ = "submissionForSubmittals"

    id = Column(Integer, primary_key=True, index=True)
    submittal = Column(Integer, ForeignKey("submittals.id", ondelete="CASCADE"), nullable=False)
    module = Column(Integer, ForeignKey("modules.id", ondelete="CASCADE"), nullable=False)
    project = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    user = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=True)

    submittedVia = Column(Enum(SubmittedViaEnum), nullable=False)
    submittedByUserId = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)

    submissionText = Column(String, nullable=True)
    submissionLink = Column(String, nullable=True)
    submissionFile = Column(String, nullable=True)

    comment = Column(String, nullable=True)
    status = Column(Enum(SubmissionStatusEnum), nullable=False)
    point = Column(Integer, nullable=True)
    lateSubmission = Column(Boolean, default=False, nullable=False)

    # Relationships (optional, for ORM ease)
    # module = relationship("Module")
    # submittal = relationship("Submittal")
    # user = relationship("User", foreign_keys=[user])
    # team = relationship("Team")
    # submitted_by_user = relationship("User", foreign_keys=[submitted_by_user_id])
