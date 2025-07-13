from pydantic import BaseModel, model_validator
from typing import Optional
from datetime import datetime
from .models import SubmissionStatusEnum, SubmittedViaEnum

class SubmissionForModuleCreateRequest(BaseModel):
    module_id: int
    project_id: int
    
class SubmissionForModuleCreateResponse(BaseModel):
    id: int
    module: int
    project: int
    user: Optional[int] = None
    submittedVia: str
    submittedByUserId: int
    comment: Optional[str] = None
    status: str
    startedByUserId: int
    point: Optional[int] = None
    lateSubmission: bool
    createdAt: Optional[datetime] = None
    updatedAt: Optional[datetime] = None

    class Config:
        from_attributes = True

class SubmissionForModuleGetResponse(SubmissionForModuleCreateResponse):
    pass

class SubmissionForModuleUpdateRequest(BaseModel):
    comment: Optional[str] = None
    status: Optional[SubmissionStatusEnum] = None
    point: Optional[int] = None
    lateSubmission: Optional[bool] = None

class SubmissionForModuleUpdateResponse(SubmissionForModuleCreateResponse):
    pass

class SubmissionForModuleCompleteRequest(BaseModel):
    module_id: int
    project_id: int

class SubmissionForModuleCompleteResponse(SubmissionForModuleCreateResponse):
    pass
