from sqlalchemy import Column, Integer, ForeignKey, DateTime, String, Text, Boolean
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base

class LeaderboardEntry(Base):
    """
    Model for caching leaderboard data for performance
    Updated whenever point transactions occur
    """
    __tablename__ = "leaderboardEntries"

    id = Column(Integer, primary_key=True, index=True)
    userId = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True)
    
    # Point totals
    totalPoints = Column(Integer, default=0, nullable=False)
    projectCompletionPoints = Column(Integer, default=0, nullable=False)
    moduleCompletionPoints = Column(Integer, default=0, nullable=False)
    bonusPoints = Column(Integer, default=0, nullable=False)
    
    # Statistics
    projectsCompleted = Column(Integer, default=0, nullable=False)
    modulesCompleted = Column(Integer, default=0, nullable=False)
    averageScore = Column(Integer, default=0, nullable=True)  # Average percentage score
    
    # Rankings
    globalRank = Column(Integer, nullable=True)
    monthlyRank = Column(Integer, nullable=True)
    weeklyRank = Column(Integer, nullable=True)
    
    # Activity tracking
    lastActivityAt = Column(DateTime(timezone=True), nullable=True)
    isActive = Column(Boolean, default=True, nullable=False)
    
    # Timestamps
    createdAt = Column(DateTime(timezone=True), server_default=func.now())
    updatedAt = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    user = relationship("User", foreign_keys=[userId])

    def __repr__(self):
        return f"<LeaderboardEntry id={self.id} user={self.userId} points={self.totalPoints} rank={self.globalRank}>"
