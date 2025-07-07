from pydantic import BaseModel, model_validator, field_validator
from enum import Enum
from datetime import datetime
from typing import Optional
from app.exceptions.models import CustomError

class PointShareType(str, Enum):
    individual = "individual"
    shared = "shared"

class ProjectConfigurationCreateRequest(BaseModel):
    projectId: int
    guestViewable: bool
    enabledDiscussion: bool
    individual: bool
    team: bool
    teamSizeMin: Optional[int] = None
    teamSizeMax: Optional[int] = None
    pointShare: PointShareType
    @model_validator(mode="before")
    @classmethod
    def validate_required_fields(cls, values):
        if "projectId" not in values or not str(values.get("projectId", "")):
            raise CustomError(status_code=422, message="projectId field is required")
        if "guestViewable" not in values or not str(values.get("guestViewable", "")):
            raise CustomError(status_code=422, message="guestViewable field is required")
        if "enabledDiscussion" not in values or not str(values.get("enabledDiscussion", "")):
            raise CustomError(status_code=422, message="enabledDiscussion field is required")
        if "individual" not in values or not str(values.get("individual", "")):
            raise CustomError(status_code=422, message="individual field is required")
        if "team" not in values or not str(values.get("team", "")):
            raise CustomError(status_code=422, message="team field is required")
        if values.get("team") and (("teamSizeMin" not in values or not str(values.get("teamSizeMin", "")) or ("teamSizeMax" not in values or not str(values.get("teamSizeMax", ""))))):
            raise CustomError(status_code=422, message="teamSizeMin and teamSizeMax field is required if team is true")
        if "pointShare" not in values or not str(values.get("pointShare", "")):
            raise CustomError(status_code=422, message="pointShare field is required")
        return values
    
    @field_validator("teamSizeMin")
    @classmethod
    def validate_team_size_min(cls, v: Optional[int]) -> Optional[int]:
        if v is not None and v < 2:
            raise CustomError(status_code=422, message="teamSizeMin must be greater than or equal to 2")
        return v

    @field_validator("teamSizeMax")
    @classmethod
    def validate_team_size_max(cls, v: Optional[int]) -> Optional[int]:
        if v is not None and v < 2:
            raise CustomError(status_code=422, message="teamSizeMax must be greater than or equal to 2")
        return v


class ProjectConfigurationCreateResponse(BaseModel):
    id: int
    projectId: int
    guestViewable: bool
    enabledDiscussion: bool
    individual: bool
    team: bool
    teamSizeMin: Optional[int] = None
    teamSizeMax: Optional[int] = None
    pointShare: PointShareType
    createdAt: datetime
    updatedAt: Optional[datetime] = None
    class Config:
        orm_mode = True
        extra = "ignore"

class ProjectConfigurationGetResponse(ProjectConfigurationCreateResponse):
    pass