import uuid
from sqlalchemy import Column, String, Enum, ForeignKey, Integer
from app.database import Base
import enum

class SubmissionTypeEnum(str, enum.Enum):
    text = "text"
    link = "link"
    file = "file"

class SubmittedViaEnum(str, enum.Enum):
    user = "user"
    team = "team"

class SubmissionForSubmittal(Base):
    __tablename__ = "submissionForSubmittals"

    id = Column(Integer, primary_key=True, index=True)
    module = Column(Integer, ForeignKey("modules.id", ondelete="CASCADE"), nullable=False)
    submittal = Column(Integer, ForeignKey("submittals.id", ondelete="CASCADE"), nullable=False)

    type = Column(Enum(SubmissionTypeEnum), nullable=False)

    text = Column(String, nullable=True)
    link = Column(String, nullable=True)
    file = Column(String, nullable=True)

    user = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=True)
    # team = Column(Integer, ForeignKey("teams.id", ondelete="CASCADE"), nullable=True)

    submittedVia = Column(Enum(SubmittedViaEnum), nullable=False)
    submittedByUserId = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)

    comment = Column(String, nullable=True)

    # Relationships (optional, for ORM ease)
    # module = relationship("Module")
    # submittal = relationship("Submittal")
    # user = relationship("User", foreign_keys=[user])
    # team = relationship("Team")
    # submitted_by_user = relationship("User", foreign_keys=[submitted_by_user_id])
