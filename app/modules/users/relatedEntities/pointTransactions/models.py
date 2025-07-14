from sqlalchemy import Column, Integer, ForeignKey, DateTime, String, Text, Enum
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base
import enum

class TransactionType(str, enum.Enum):
    """Types of point transactions"""
    project_completion = "project_completion"
    module_completion = "module_completion"
    bonus_award = "bonus_award"
    penalty_deduction = "penalty_deduction"
    manual_adjustment = "manual_adjustment"

class TransactionStatus(str, enum.Enum):
    """Status of point transactions"""
    pending = "pending"
    completed = "completed"
    reversed = "reversed"

class PointTransaction(Base):
    """
    Model for tracking all point transactions
    Provides complete audit trail for user points
    """
    __tablename__ = "pointTransactions"

    id = Column(Integer, primary_key=True, index=True)
    userId = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    
    # Transaction details
    points = Column(Integer, nullable=False)  # Can be positive or negative
    transactionType = Column(Enum(TransactionType), nullable=False)
    status = Column(Enum(TransactionStatus), default=TransactionStatus.completed, nullable=False)
    
    # Source tracking
    projectId = Column(Integer, ForeignKey("projects.id", ondelete="SET NULL"), nullable=True)
    moduleId = Column(Integer, ForeignKey("modules.id", ondelete="SET NULL"), nullable=True)
    submissionForProjectId = Column(Integer, ForeignKey("submissionForProjects.id", ondelete="SET NULL"), nullable=True)
    submissionForModuleId = Column(Integer, ForeignKey("submissionForModules.id", ondelete="SET NULL"), nullable=True)
    
    # Transaction metadata
    description = Column(Text, nullable=True)
    awardedByUserId = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    
    # User balance tracking
    previousBalance = Column(Integer, nullable=False)
    newBalance = Column(Integer, nullable=False)
    
    # Timestamps
    createdAt = Column(DateTime(timezone=True), server_default=func.now())
    updatedAt = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    user = relationship("User", foreign_keys=[userId])
    project = relationship("Project", foreign_keys=[projectId])
    module = relationship("Module", foreign_keys=[moduleId])
    awardedBy = relationship("User", foreign_keys=[awardedByUserId])

    def __repr__(self):
        return f"<PointTransaction id={self.id} user={self.userId} points={self.points} type={self.transactionType}>"
