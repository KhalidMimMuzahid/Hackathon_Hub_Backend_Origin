from sqlalchemy import Column, Integer, String, ForeignKey, Text, Enum
from sqlalchemy.orm import relationship
from app.database import Base
import enum


class RewardForEnum(str, enum.Enum):
    individual = "individual"
    team = "team"


class Reward(Base):
    __tablename__ = "rewards"

    id = Column(Integer, primary_key=True, index=True)

    project = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    title = Column(String(255), nullable=False)

    rewardFor = Column(Enum(RewardForEnum), nullable=False)

    photoUrl = Column(String(255), nullable=True)
    description = Column(Text, nullable=True)

    # Relationships
    project_ref = relationship("Project", backref="rewards")

    def __repr__(self):
        return f"<Reward id={self.id} title={self.title} for={self.rewardFor}>"
