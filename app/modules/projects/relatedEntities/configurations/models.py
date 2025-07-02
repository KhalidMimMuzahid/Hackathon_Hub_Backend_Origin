from sqlalchemy import Column, Integer, Boolean, DateTime, Enum, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base
from sqlalchemy.sql import func
import enum

# Enum for point share options
class PointShareType(str, enum.Enum):
    individual = "individual"
    shared = "shared"

class Configuration(Base):
    __tablename__ = "configurations"

    id = Column(Integer, primary_key=True, index=True)

    project = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    
    guestViewable = Column(Boolean, default=False)
    enabledDiscussion = Column(Boolean, default=False)
    individual = Column(Boolean, default=True)
    team = Column(Boolean, default=False)

    teamSizeMin = Column(Integer, nullable=True)
    teamSizeMax = Column(Integer, nullable=True)

    pointShare = Column(Enum(PointShareType), default=PointShareType.individual)

    # Optional: Relationship to Project
    project_ref = relationship("Project", backref="configuration", uselist=False)
    
    createdAt = Column(DateTime(timezone=True), server_default=func.now())
    updatedAt = Column(DateTime(timezone=True), onupdate=func.now())

    def __repr__(self):
        return f"<Configuration id={self.id} project={self.project} team={self.team} pointShare={self.pointShare}>"
