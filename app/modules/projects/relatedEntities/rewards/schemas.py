from pydantic import BaseModel
from typing import Optional
from enum import Enum
from pydantic import model_validator, field_validator
from app.exceptions.models import CustomError
from datetime import datetime
class RewardForEnum(Enum):
    individual = "individual"
    team = "team"



class RewardCreateRequest(BaseModel):
    projectId: int
    title: str
    # photoUrl: Optional[str] = None
    description: Optional[str] = None
    rewardFor: RewardForEnum

    @model_validator(mode="before")
    @classmethod
    def validate_fields(cls, values):
        required_fields = ["projectId", "title", "rewardFor"]
        for field in required_fields:
            if not values.get(field):
                raise CustomError(status_code=422, message=f"{field} field is required")
        # Validate rewardFor is a valid enum
        reward_for = values.get("rewardFor")
        
        if not isinstance(reward_for, RewardForEnum):
            try:
                reward_for = RewardForEnum(reward_for)
                values["rewardFor"] = reward_for
            except Exception:
                raise CustomError(
                    status_code=422,
                    message=f"Invalid rewardFor value: {values.get('rewardFor')}. Must be one of: {[e.value for e in RewardForEnum]}"
                )
        return values

class RewardCreateResponse(BaseModel):
    id: int
    projectId: int
    title: str
    photoUrl: Optional[str] = None
    description: Optional[str] = None
    rewardFor: RewardForEnum
    createdAt: datetime
    updatedAt: Optional[datetime] = None

    class Config:
        orm_mode = True


class RewardGetResponse(RewardCreateResponse):
    pass