from sqlalchemy import Column, Integer, String, ForeignKey, Text, DateTime ,Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base
import enum


class RewardForEnum(str, enum.Enum):
    individual = "individual"
    team = "team"


class Reward(Base):
    __tablename__ = "rewards"

    id = Column(Integer, primary_key=True, index=True)

    projectId = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    
    title = Column(String(255), nullable=False)



    photoUrl = Column(String(255), nullable=True)
    description = Column(Text, nullable=True)
    rewardFor = Column(Enum(RewardForEnum), nullable=False)

    # Relationships
    project = relationship("Project", back_populates="rewards")


    createdAt = Column(DateTime(timezone=True), server_default=func.now())
    updatedAt = Column(DateTime(timezone=True), onupdate=func.now())

    def __repr__(self):
        return f"<Reward id={self.id} title={self.title} for={self.rewardFor}>"
