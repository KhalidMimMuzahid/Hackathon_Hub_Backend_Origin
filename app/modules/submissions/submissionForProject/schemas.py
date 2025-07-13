from pydantic import BaseModel, model_validator
from typing import Optional
from datetime import datetime
from .models import SubmissionStatusEnum, SubmittedViaEnum

class SubmissionForProjectCreateRequest(BaseModel):
    project_id: int
    
class SubmissionForProjectCreateResponse(BaseModel):
    id: int
    project: int
    user: Optional[int] = None
    submittedVia: str
    submittedByUserId: int
    comment: Optional[str] = None
    status: str
    point: Optional[int] = None
    lateSubmission: bool
    createdAt: Optional[datetime] = None
    updatedAt: Optional[datetime] = None

    class Config:
        from_attributes = True

class SubmissionForProjectGetResponse(SubmissionForProjectCreateResponse):
    pass

class SubmissionForProjectUpdateRequest(BaseModel):
    comment: Optional[str] = None
    status: Optional[SubmissionStatusEnum] = None
    point: Optional[int] = None
    lateSubmission: Optional[bool] = None

class SubmissionForProjectUpdateResponse(SubmissionForProjectCreateResponse):
    pass
