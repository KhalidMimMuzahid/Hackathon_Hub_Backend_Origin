from sqlalchemy import Column, Integer, ForeignKey, DateTime, Boolean, String, Text, Float, Enum
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base
import enum

class ProjectJudge(Base):
    """
    Model for assigning judges to projects
    Only project creators and system admins can assign judges
    """
    __tablename__ = "projectJudges"

    id = Column(Integer, primary_key=True, index=True)
    projectId = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    judgeUserId = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    assignedByUserId = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    
    # Judge permissions and settings
    isActive = Column(Boolean, default=True, nullable=False)
    canScoreModules = Column(Boolean, default=True, nullable=False)
    canViewAllSubmissions = Column(Boolean, default=True, nullable=False)
    
    # Optional invitation details
    invitationMessage = Column(Text, nullable=True)
    invitationAccepted = Column(Boolean, default=False, nullable=False)
    invitationAcceptedAt = Column(DateTime(timezone=True), nullable=True)
    
    # Timestamps
    createdAt = Column(DateTime(timezone=True), server_default=func.now())
    updatedAt = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    project = relationship("Project", foreign_keys=[projectId])
    judge = relationship("User", foreign_keys=[judgeUserId])
    assignedBy = relationship("User", foreign_keys=[assignedByUserId])

    def __repr__(self):
        return f"<ProjectJudge id={self.id} project={self.projectId} judge={self.judgeUserId}>"


class ScoreStatusEnum(enum.Enum):
    """Status of scoring for a submission"""
    PENDING = "pending"
    IN_REVIEW = "in_review"
    COMPLETED = "completed"


class SubmissionScore(Base):
    """
    Model for storing judge scores for individual submissions
    Each submission can be scored by multiple judges
    """
    __tablename__ = "submissionScores"

    id = Column(Integer, primary_key=True, index=True)

    # Foreign keys
    submissionForSubmittalId = Column(Integer, ForeignKey("submissionForSubmittals.id", ondelete="CASCADE"), nullable=False)
    judgeId = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    projectJudgeId = Column(Integer, ForeignKey("projectJudges.id", ondelete="CASCADE"), nullable=False)

    # Scoring data
    score = Column(Float, nullable=True)  # Actual score (e.g., 8.5 out of 10)
    maxScore = Column(Float, default=10.0, nullable=False)  # Maximum possible score
    comments = Column(Text, nullable=True)  # Judge's feedback

    # Status and workflow
    status = Column(Enum(ScoreStatusEnum), default=ScoreStatusEnum.PENDING, nullable=False)
    isReviewed = Column(Boolean, default=False, nullable=False)  # Has judge reviewed before final submission

    # Timestamps
    createdAt = Column(DateTime(timezone=True), server_default=func.now())
    updatedAt = Column(DateTime(timezone=True), onupdate=func.now())
    reviewedAt = Column(DateTime(timezone=True), nullable=True)  # When moved to review
    completedAt = Column(DateTime(timezone=True), nullable=True)  # When finalized

    # Relationships
    # submission = relationship("SubmissionForSubmittal", foreign_keys=[submissionForSubmittalId])  # Uncomment when model is available
    judge = relationship("User", foreign_keys=[judgeId])
    projectJudge = relationship("ProjectJudge", foreign_keys=[projectJudgeId])

    def __repr__(self):
        return f"<SubmissionScore id={self.id} submission={self.submissionForSubmittalId} judge={self.judgeId} score={self.score}>"


class ModuleScoringSession(Base):
    """
    Model for tracking judge scoring sessions for modules
    Helps manage the review workflow and bulk operations
    """
    __tablename__ = "moduleScoringSessions"

    id = Column(Integer, primary_key=True, index=True)

    # Foreign keys
    moduleId = Column(Integer, ForeignKey("modules.id", ondelete="CASCADE"), nullable=False)
    judgeId = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    projectJudgeId = Column(Integer, ForeignKey("projectJudges.id", ondelete="CASCADE"), nullable=False)

    # Session status
    status = Column(Enum(ScoreStatusEnum), default=ScoreStatusEnum.PENDING, nullable=False)
    totalSubmissions = Column(Integer, default=0, nullable=False)
    scoredSubmissions = Column(Integer, default=0, nullable=False)

    # Review mode tracking
    isInReviewMode = Column(Boolean, default=False, nullable=False)
    reviewStartedAt = Column(DateTime(timezone=True), nullable=True)

    # Timestamps
    createdAt = Column(DateTime(timezone=True), server_default=func.now())
    updatedAt = Column(DateTime(timezone=True), onupdate=func.now())
    completedAt = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    # module = relationship("Module", foreign_keys=[moduleId])  # Uncomment when Module model is available
    judge = relationship("User", foreign_keys=[judgeId])
    projectJudge = relationship("ProjectJudge", foreign_keys=[projectJudgeId])

    def __repr__(self):
        return f"<ModuleScoringSession id={self.id} module={self.moduleId} judge={self.judgeId} status={self.status}>"
