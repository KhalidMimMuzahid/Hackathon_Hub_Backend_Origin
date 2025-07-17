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


class PointTransaction(Base):
    """
    Model for tracking all point transactions in the system.
    This enables leaderboard functionality with time-based filtering
    and provides complete audit trail of point awards.
    """
    __tablename__ = 'pointTransactions'
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Point details
    points = Column(Integer, nullable=False)  # Can be positive or negative
    transactionType = Column(Enum(TransactionType), nullable=False)
    description = Column(Text, nullable=True)  # Optional description of the transaction
    
    # User relationships
    solverUserId = Column(Integer, ForeignKey('users.id'), nullable=False, index=True)
    judgeUserId = Column(Integer, ForeignKey('users.id'), nullable=True, index=True)  # Null for system transactions
    
    # Project/Module relationships
    moduleId = Column(Integer, ForeignKey('modules.id'), nullable=True, index=True)  # Null for non-module transactions
    projectId = Column(Integer, ForeignKey('projects.id'), nullable=True, index=True)  # For easier querying
    
    # Submission relationship for audit trail
    submissionForModuleId = Column(Integer, ForeignKey('submissionForModules.id'), nullable=True, index=True)
    
    # Timestamps
    createdAt = Column(DateTime(timezone=True), server_default=func.now(), index=True)  # Indexed for time-based queries
    updatedAt = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    solver = relationship("User", foreign_keys=[solverUserId], back_populates="pointTransactionsReceived")
    judge = relationship("User", foreign_keys=[judgeUserId], back_populates="pointTransactionsAwarded")
    module = relationship("Module", back_populates="pointTransactions")
    project = relationship("Project", back_populates="pointTransactions")
    submissionForModule = relationship("SubmissionForModule", back_populates="pointTransactions")
    
    def __repr__(self):
        return f"<PointTransaction id={self.id} solver={self.solverUserId} points={self.points} type={self.transactionType.value}>"
