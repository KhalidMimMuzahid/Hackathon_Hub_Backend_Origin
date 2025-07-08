from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Enum, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base
import enum




class AchievementRuleEnum(str, enum.Enum):
    r_01_min___point_on_whole_project = "r_01_min___point_on_whole_project"
    r_02_min___module_completion = "r_02_min___module_completion"
    # r_03_be_one_of_the_first___player_on_module___ = "r_03_be_one_of_the_first___player_on_module___"
    r_04_be_one_of_the_first___players_on_the_project = "r_04_be_one_of_the_first___players_on_the_project"
    r_05_earn_min_half_point_in_each_module = "r_05_earn_min_half_point_in_each_module"
    # r_06_min___point_on_module___ = "r_06_min___point_on_module___"


class AchievementForEnum(str, enum.Enum):
    individual = "individual"
    team = "team"


class Achievement(Base):
    __tablename__ = "achievements"

    id = Column(Integer, primary_key=True, index=True)

    
    title = Column(String(255), nullable=False)
    photoUrl = Column(String(255), nullable=False)
    
    descriptionBeforeUnLocked = Column(Text, nullable=True)
    descriptionAfterUnLocked = Column(Text, nullable=True)
    
    rule = Column(Enum(AchievementRuleEnum), nullable=False)
    achievementFor = Column(Enum(AchievementForEnum), nullable=False)

    # Rule-specific fields
    r_01_minPoint = Column(Integer, nullable=True)

    r_02_totalModuleCompletion = Column(Integer, nullable=True)

    r_03_firstNthPlayer = Column(Integer, nullable=True)
    r_03_moduleId = Column(Integer, ForeignKey("modules.id"), nullable=True)

    r_04_firstNthPlayer = Column(Integer, nullable=True)

    r_06_minPoint = Column(Integer, nullable=True)
    r_06_moduleId = Column(Integer, ForeignKey("modules.id"), nullable=True)


    projectId = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    
    # Relationships
    project = relationship("Project", back_populates="achievements")
    r_03_module = relationship("Module", foreign_keys=[r_03_moduleId], back_populates="r_03_achievements", lazy="joined")
    r_06_module = relationship("Module", foreign_keys=[r_06_moduleId], back_populates="r_06_achievements", lazy="joined")




    createdAt = Column(DateTime(timezone=True), server_default=func.now())
    updatedAt = Column(DateTime(timezone=True), onupdate=func.now())

    def __repr__(self):
        return f"<Achievement id={self.id} title={self.title} rule={self.rule}>"
