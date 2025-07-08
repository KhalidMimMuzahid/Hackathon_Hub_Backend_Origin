from pydantic import BaseModel
from typing import Optional
from enum import Enum
from pydantic import model_validator, field_validator
from app.exceptions.models import CustomError
from datetime import datetime


class AchievementRuleEnum(Enum):
    r_01_min___point_on_whole_project = "r_01_min___point_on_whole_project"
    r_02_min___module_completion = "r_02_min___module_completion"
    # r_03_be_one_of_the_first___player_on_module___ = "r_03_be_one_of_the_first___player_on_module___"
    r_04_be_one_of_the_first___players_on_the_project = "r_04_be_one_of_the_first___players_on_the_project"
    r_05_earn_min_half_point_in_each_module = "r_05_earn_min_half_point_in_each_module"
    # r_06_min___point_on_module___ = "r_06_min___point_on_module___"

class AchievementForEnum(Enum):
    individual = "individual"
    team = "team"


class AchievementCreateRequest(BaseModel):
    projectId: int
    title: str
    # photoUrl: str
    descriptionBeforeUnLocked: Optional[str] = None
    descriptionAfterUnLocked: Optional[str] = None
    rule: AchievementRuleEnum
    achievementFor: AchievementForEnum

    # Rule-specific fields
    r_01_minPoint: Optional[int] = None
    r_02_totalModuleCompletion: Optional[int] = None
    # r_03_firstNthPlayer: Optional[int] = None
    # r_03_moduleId: Optional[int] = None
    r_04_firstNthPlayer: Optional[int] = None
    # r_06_minPoint: Optional[int] = None
    # r_06_moduleId: Optional[int] = None

    @model_validator(mode="before")
    @classmethod
    def validate_fields(cls, values):
        required_fields = ["projectId", "title", "rule", "achievementFor"]
        for field in required_fields:
            if not values.get(field):
                raise CustomError(status_code=422, message=f"{field} field is required")

        rule = values.get("rule")

        # Check if rule is a valid AchievementRuleEnum value
        if not isinstance(rule, AchievementRuleEnum):
            try:
                rule = AchievementRuleEnum(rule)
                values["rule"] = rule  # update with enum instance if possible
            except Exception:
                raise CustomError(
                    status_code=422,
                    message=f"Invalid rule value: {values.get('rule')}. Must be one of: {[e.value for e in AchievementRuleEnum]}"
                )
        # Rule-specific validation
        if rule == AchievementRuleEnum.r_01_min___point_on_whole_project:
            if values.get("r_01_minPoint") is None:
                raise CustomError(status_code=422, message="r_01_minPoint is required for this rule")
            if values["r_01_minPoint"] < 0:
                raise CustomError(status_code=422, message="r_01_minPoint must be a non-negative integer")
        elif rule == AchievementRuleEnum.r_02_min___module_completion:
            if values.get("r_02_totalModuleCompletion") is None:
                raise CustomError(status_code=422, message="r_02_totalModuleCompletion is required for this rule")
            if values["r_02_totalModuleCompletion"] < 0:
                raise CustomError(status_code=422, message="r_02_totalModuleCompletion must be a non-negative integer")
        elif rule == AchievementRuleEnum.r_04_be_one_of_the_first___players_on_the_project:
            if values.get("r_04_firstNthPlayer") is None:
                raise CustomError(status_code=422, message="r_04_firstNthPlayer is required for this rule")
            if values["r_04_firstNthPlayer"] <= 0:
                raise CustomError(status_code=422, message="r_04_firstNthPlayer must be a positive integer")
        
        achievement_for = values.get("achievementFor")
        if not isinstance(achievement_for, AchievementForEnum):
            try:
                achievement_for = AchievementForEnum(achievement_for)
                values["achievementFor"] = achievement_for  # update with enum instance if possible
            except Exception:
                raise CustomError(
                    status_code=422,
                    message=f"Invalid achievementFor value: {values.get('achievementFor')}. Must be one of: {[e.value for e in AchievementForEnum]}"
                )
        # Add more rule-specific validations as needed

        return values



class AchievementCreateResponse(BaseModel):
    id: int
    projectId: int
    title: str
    photoUrl: Optional[str] = None
    descriptionBeforeUnLocked: Optional[str] = None
    descriptionAfterUnLocked: Optional[str] = None
    rule: AchievementRuleEnum
    achievementFor: AchievementForEnum

    # Rule-specific fields
    r_01_minPoint: Optional[int] = None
    r_02_totalModuleCompletion: Optional[int] = None
    r_04_firstNthPlayer: Optional[int] = None

    createdAt: datetime
    updatedAt: Optional[datetime] = None

    class Config:
        orm_mode = True

class AchievementGetResponse(AchievementCreateResponse):
    pass