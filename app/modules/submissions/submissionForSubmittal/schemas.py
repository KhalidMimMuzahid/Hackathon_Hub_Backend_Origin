from pydantic import BaseModel, model_validator
from typing import Optional
from datetime import datetime
from .models import SubmissionStatusEnum, SubmittedViaEnum

class SubmissionForSubmittalCreateRequest(BaseModel):
    submittal_id: int
    module_id: int
    project_id: int
    submission_text: Optional[str] = None
    submission_link: Optional[str] = None
    # submission_file will be handled separately as UploadFile
    
class SubmissionForSubmittalCreateResponse(BaseModel):
    id: int
    submittal: int
    module: int
    project: int
    user: Optional[int] = None
    submittedVia: str
    submittedByUserId: int
    submissionText: Optional[str] = None
    submissionLink: Optional[str] = None
    submissionFile: Optional[str] = None
    comment: Optional[str] = None
    status: str
    point: Optional[int] = None
    lateSubmission: bool
    createdAt: Optional[datetime] = None
    updatedAt: Optional[datetime] = None

    class Config:
        from_attributes = True

class SubmissionForSubmittalGetResponse(SubmissionForSubmittalCreateResponse):
    pass

class SubmissionForSubmittalUpdateRequest(BaseModel):
    submission_text: Optional[str] = None
    submission_link: Optional[str] = None
    # submission_file will be handled separately as UploadFile

class SubmissionForSubmittalUpdateResponse(SubmissionForSubmittalCreateResponse):
    pass

class SubmissionForSubmittalGradeRequest(BaseModel):
    comment: Optional[str] = None
    status: Optional[SubmissionStatusEnum] = None
    point: Optional[int] = None
    lateSubmission: Optional[bool] = None

class SubmissionForSubmittalGradeResponse(SubmissionForSubmittalCreateResponse):
    pass
