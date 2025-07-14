from sqlalchemy import Column, Integer, ForeignKey, DateTime, Boolean, String, Text
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base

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
