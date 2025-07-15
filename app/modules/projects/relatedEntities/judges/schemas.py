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
    userEmail: str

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
