from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from enum import Enum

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


# Scoring System Schemas

class ScoreStatusEnum(str, Enum):
    """Status of scoring for a submission"""
    PENDING = "pending"
    IN_REVIEW = "in_review"
    COMPLETED = "completed"


class SubmissionScoreRequest(BaseModel):
    """Request to score a submission"""
    submissionForSubmittalId: int
    score: Optional[float] = None
    maxScore: float = 10.0
    comments: Optional[str] = None


class SubmissionScoreResponse(BaseModel):
    """Response for submittal scoring"""
    id: int
    submissionForSubmittalId: int
    score: Optional[float]
    maxScore: float
    comments: Optional[str]
    status: str
    createdAt: Optional[datetime]
    updatedAt: Optional[datetime]

    class Config:
        from_attributes = True


class SubmissionScoreResponse(BaseModel):
    """Response for submission score"""
    id: int
    submissionForSubmittalId: int
    judgeId: int
    score: Optional[float]
    maxScore: float
    comments: Optional[str]
    status: ScoreStatusEnum
    isReviewed: bool
    createdAt: datetime
    updatedAt: Optional[datetime]
    reviewedAt: Optional[datetime]
    completedAt: Optional[datetime]

    class Config:
        from_attributes = True


class ModuleScoringSessionResponse(BaseModel):
    """Response for module scoring session"""
    id: int
    moduleId: int
    judgeId: int
    status: ScoreStatusEnum
    totalSubmissions: int
    scoredSubmissions: int
    isInReviewMode: bool
    reviewStartedAt: Optional[datetime]
    createdAt: datetime
    updatedAt: Optional[datetime]
    completedAt: Optional[datetime]

    class Config:
        from_attributes = True


class SubmissionForScoringResponse(BaseModel):
    """Detailed submission data for scoring interface"""
    id: int
    submissionForSubmittalId: int
    submissionData: str  # The actual submission (link, file path, etc.)
    submissionType: str  # "link", "file", etc.
    submittedAt: datetime

    # User info
    userId: int
    userName: str
    # userEmail: str

    # Submittal info
    submittalId: int
    submittalTitle: str
    submittalType: str
    requirementNo: int

    # Current score (if any)
    currentScore: Optional[SubmissionScoreResponse]

    class Config:
        from_attributes = True


class ModuleScoringOverviewResponse(BaseModel):
    """Overview of module scoring for judge"""
    moduleId: int
    moduleTitle: str
    moduleDescription: Optional[str]

    # Scoring progress
    totalSubmissions: int
    scoredSubmissions: int
    pendingSubmissions: int

    # Session info
    scoringSession: Optional[ModuleScoringSessionResponse]

    # Submissions grouped by submittal
    submissionsBySubmittal: List[dict]  # Will contain submittal info and submissions

    class Config:
        from_attributes = True


class BulkScoreRequest(BaseModel):
    """Request to submit multiple scores at once"""
    moduleId: int
    scores: List[SubmissionScoreRequest]
    moveToReview: bool = False


class ReviewModeRequest(BaseModel):
    """Request to enter or exit review mode"""
    moduleId: int
    enterReview: bool


class FinalizeScoresRequest(BaseModel):
    """Request to finalize all scores for a module"""
    moduleId: int


class ModuleCompletionRequest(BaseModel):
    """Request to complete module scoring (approve/reject)"""
    submissionId: int
    isApproved: bool
    points: Optional[int] = None


class ModuleCompletionResponse(BaseModel):
    """Response for module completion"""
    submissionId: int
    moduleId: int
    status: str
    points: Optional[int]
    isApproved: bool
    updatedAt: datetime

    class Config:
        from_attributes = True


# Judge Module Overview Schemas

class ModuleSubmissionStats(BaseModel):
    """Statistics for module submissions"""
    total: int
    started: int
    pending: int
    approved: int
    rejected: int

    class Config:
        from_attributes = True


class JudgeModuleOverviewResponse(BaseModel):
    """Module overview for judge with submission statistics"""
    id: int
    title: str
    description: Optional[str]
    points: int
    moduleNo: int
    category: str
    publishedOn: datetime
    expiredOn: Optional[datetime]

    # Submission statistics
    submissionStats: ModuleSubmissionStats

    # Judge permissions for this module
    canScore: bool
    canViewAll: bool

    class Config:
        from_attributes = True


class ModuleSubmissionListResponse(BaseModel):
    """Response for module submission list"""
    id: int
    moduleId: int
    userId: int
    userName: str
    # userEmail: str
    status: str
    point: Optional[int]
    createdAt: datetime
    updatedAt: Optional[datetime]
    submittedAt: Optional[datetime]

    class Config:
        from_attributes = True


# Submission Details Schemas

class SubmittalInfo(BaseModel):
    """Submittal information"""
    id: int
    title: str
    type: str
    requirementNo: int

    class Config:
        from_attributes = True


class SubmissionForSubmittalInfo(BaseModel):
    """Submission for submittal information"""
    id: int
    submittalId: int
    submissionForModuleId: int
    content: Optional[str]
    file: Optional[str]
    status: str
    createdAt: datetime
    updatedAt: Optional[datetime]

    class Config:
        from_attributes = True


class SubmissionScoreInfo(BaseModel):
    """Submission score information"""
    id: int
    score: Optional[float]
    maxScore: float
    comments: Optional[str]
    status: str
    isReviewed: bool
    createdAt: datetime
    updatedAt: Optional[datetime]

    class Config:
        from_attributes = True


class SubmittalSubmissionData(BaseModel):
    """Combined submittal and submission data"""
    submittal: SubmittalInfo
    submission: Optional[SubmissionForSubmittalInfo]
    score: Optional[SubmissionScoreInfo]

    class Config:
        from_attributes = True


class ModuleInfo(BaseModel):
    """Module information"""
    id: int
    title: str
    points: int

    class Config:
        from_attributes = True


class SubmissionInfo(BaseModel):
    """Submission information"""
    id: int
    moduleId: int
    userId: int
    userName: str
    # userEmail: str
    status: str
    point: Optional[int]
    createdAt: datetime
    updatedAt: Optional[datetime]
    submittedAt: Optional[datetime]

    class Config:
        from_attributes = True


class ScoringStatus(BaseModel):
    """Scoring status information"""
    isInReviewMode: bool
    isCompleted: bool

    class Config:
        from_attributes = True


class SubmissionDetailsResponse(BaseModel):
    """Response for submission details"""
    module: ModuleInfo
    submission: SubmissionInfo
    submittals: List[SubmittalSubmissionData]
    scoringStatus: ScoringStatus
    canScore: bool

    class Config:
        from_attributes = True
