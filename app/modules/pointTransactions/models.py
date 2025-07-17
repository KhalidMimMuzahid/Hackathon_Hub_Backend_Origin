from sqlalchemy import Column, Integer, String, DateTime, Text, Enum, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base
from sqlalchemy.sql import func
import enum


class TransactionType(enum.Enum):
    """Types of point transactions"""
    module_completion = "module_completion"
    project_completion = "project_completion"
    bonus_award = "bonus_award"
    penalty_deduction = "penalty_deduction"
    manual_adjustment = "manual_adjustment"


class TransactionStatus(enum.Enum):
    """Status of point transactions"""
    pending = "pending"
    completed = "completed"
    failed = "failed"
    cancelled = "cancelled"


class PointTransaction(Base):
    """
    Model for tracking all point transactions in the system.
    This enables leaderboard functionality with time-based filtering
    and provides complete audit trail of point awards.
    """
    __tablename__ = 'pointTransactions'

    id = Column(Integer, primary_key=True, index=True)

    # User relationships (matching existing table structure)
    userId = Column(Integer, ForeignKey('users.id'), nullable=False, index=True)  # The user receiving/losing points
    awardedByUserId = Column(Integer, ForeignKey('users.id'), nullable=True, index=True)  # The judge/admin awarding points

    # Point details
    points = Column(Integer, nullable=False)  # Can be positive or negative
    transactionType = Column(Enum(TransactionType), nullable=False)
    status = Column(Enum(TransactionStatus), nullable=False, default=TransactionStatus.completed)
    description = Column(Text, nullable=True)  # Optional description of the transaction

    # Balance tracking (matching existing table structure)
    previousBalance = Column(Integer, nullable=False, default=0)
    newBalance = Column(Integer, nullable=False, default=0)

    # Project/Module relationships
    moduleId = Column(Integer, ForeignKey('modules.id'), nullable=True, index=True)  # Null for non-module transactions
    projectId = Column(Integer, ForeignKey('projects.id'), nullable=True, index=True)  # For easier querying

    # Submission relationships for audit trail
    submissionForModuleId = Column(Integer, ForeignKey('submissionForModules.id'), nullable=True, index=True)
    submissionForProjectId = Column(Integer, nullable=True, index=True)  # For project-level submissions

    # Timestamps
    createdAt = Column(DateTime(timezone=True), server_default=func.now(), index=True)  # Indexed for time-based queries
    updatedAt = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships (updated to match new column names)
    user = relationship("User", foreign_keys=[userId], back_populates="pointTransactionsReceived")
    awardedBy = relationship("User", foreign_keys=[awardedByUserId], back_populates="pointTransactionsAwarded")
    module = relationship("Module", back_populates="pointTransactions")
    project = relationship("Project", back_populates="pointTransactions")
    submissionForModule = relationship("SubmissionForModule", back_populates="pointTransactions")

    def __repr__(self):
        return f"<PointTransaction id={self.id} user={self.userId} points={self.points} type={self.transactionType.value}>"
