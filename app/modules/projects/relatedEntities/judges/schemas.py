from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class ProjectJudgeCreateRequest(BaseModel):
    projectId: int
    judgeUserId: int
    canScoreModules: bool = True
    canViewAllSubmissions: bool = True
    invitationMessage: Optional[str] = None

class ProjectJudgeCreateResponse(BaseModel):
    id: int
    projectId: int
    judgeUserId: int
    assignedByUserId: int
    isActive: bool
    canScoreModules: bool
    canViewAllSubmissions: bool
    invitationMessage: Optional[str] = None
    invitationAccepted: bool
    invitationAcceptedAt: Optional[datetime] = None
    createdAt: datetime
    updatedAt: Optional[datetime] = None

    class Config:
        from_attributes = True

class ProjectJudgeGetResponse(ProjectJudgeCreateResponse):
    pass

class ProjectJudgeUpdateRequest(BaseModel):
    isActive: Optional[bool] = None
    canScoreModules: Optional[bool] = None
    canViewAllSubmissions: Optional[bool] = None
    invitationMessage: Optional[str] = None

class ProjectJudgeUpdateResponse(ProjectJudgeCreateResponse):
    pass

class ProjectJudgeInvitationAcceptRequest(BaseModel):
    projectId: int
    accept: bool

class ProjectJudgeInvitationAcceptResponse(ProjectJudgeCreateResponse):
    pass

class ProjectJudgeListResponse(BaseModel):
    id: int
    projectId: int
    judgeUserId: int
    judgeName: str
    judgeUserName: str
    judgePhotoUrl: Optional[str] = None
    assignedByUserId: int
    assignedByName: str
    isActive: bool
    canScoreModules: bool
    canViewAllSubmissions: bool
    invitationAccepted: bool
    createdAt: datetime

    class Config:
        from_attributes = True

class JudgePanelProjectResponse(BaseModel):
    """Response model for judge panel showing projects where user is a judge"""
    id: int
    projectId: int
    projectTitle: str
    projectDescription: Optional[str] = None
    projectCreatorName: str
    canScoreModules: bool
    canViewAllSubmissions: bool
    invitationAccepted: bool
    invitationMessage: Optional[str] = None
    assignedAt: datetime

    class Config:
        from_attributes = True

class JudgeInvitationSummary(BaseModel):
    """Summary of pending judge invitations"""
    totalInvitations: int
    pendingInvitations: int
    acceptedInvitations: int
    declinedInvitations: int
