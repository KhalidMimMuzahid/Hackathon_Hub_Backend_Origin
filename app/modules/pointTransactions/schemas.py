from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


class TransactionTypeEnum(str, Enum):
    """Types of point transactions"""
    module_completion = "module_completion"
    project_completion = "project_completion"
    bonus_award = "bonus_award"
    penalty_deduction = "penalty_deduction"
    manual_adjustment = "manual_adjustment"


class PointTransactionCreateRequest(BaseModel):
    """Request to create a new point transaction"""
    points: int = Field(..., description="Points to award (positive) or deduct (negative)")
    transactionType: TransactionTypeEnum
    description: Optional[str] = Field(None, description="Optional description of the transaction")
    userId: int = Field(..., description="ID of the user receiving/losing points")
    awardedByUserId: Optional[int] = Field(None, description="ID of the judge awarding points (null for system transactions)")
    moduleId: Optional[int] = Field(None, description="ID of the module (for module-related transactions)")
    projectId: Optional[int] = Field(None, description="ID of the project (for easier querying)")
    submissionForModuleId: Optional[int] = Field(None, description="ID of the submission for audit trail")


class PointTransactionResponse(BaseModel):
    """Response for point transaction operations"""
    id: int
    points: int
    transactionType: TransactionTypeEnum
    description: Optional[str]
    userId: int
    awardedByUserId: Optional[int]
    moduleId: Optional[int]
    projectId: Optional[int]
    submissionForModuleId: Optional[int]
    previousBalance: int
    newBalance: int
    createdAt: datetime
    updatedAt: Optional[datetime]

    class Config:
        from_attributes = True


class PointTransactionWithDetailsResponse(PointTransactionResponse):
    """Extended response with user and project details"""
    solverUserName: Optional[str] = None
    judgeUserName: Optional[str] = None
    moduleTitle: Optional[str] = None
    projectTitle: Optional[str] = None


class PointTransactionListRequest(BaseModel):
    """Request for listing point transactions with filters"""
    solverUserId: Optional[int] = Field(None, description="Filter by solver user ID")
    judgeUserId: Optional[int] = Field(None, description="Filter by judge user ID")
    moduleId: Optional[int] = Field(None, description="Filter by module ID")
    projectId: Optional[int] = Field(None, description="Filter by project ID")
    transactionType: Optional[TransactionTypeEnum] = Field(None, description="Filter by transaction type")
    startDate: Optional[datetime] = Field(None, description="Filter transactions from this date")
    endDate: Optional[datetime] = Field(None, description="Filter transactions until this date")
    page: int = Field(1, ge=1, description="Page number")
    limit: int = Field(10, ge=1, le=100, description="Number of items per page")


class PointTransactionListResponse(BaseModel):
    """Response for point transaction list"""
    transactions: List[PointTransactionWithDetailsResponse]
    total: int
    page: int
    limit: int
    totalPages: int


class UserPointSummaryResponse(BaseModel):
    """Summary of user's point transactions"""
    userId: int
    userName: str
    totalPoints: int
    totalTransactions: int
    pointsFromModules: int
    pointsFromProjects: int
    pointsFromBonuses: int
    pointsFromPenalties: int
    pointsFromAdjustments: int
    lastTransactionAt: Optional[datetime]


class LeaderboardEntryResponse(BaseModel):
    """Single entry in the leaderboard"""
    rank: int
    userId: int
    userName: str
    name: Optional[str]
    photoUrl: Optional[str]
    points: int
    rankLevel: int
    totalTransactions: int
    lastActivityAt: Optional[datetime]


class LeaderboardRequest(BaseModel):
    """Request for leaderboard data"""
    startDate: Optional[datetime] = Field(None, description="Filter points from this date")
    endDate: Optional[datetime] = Field(None, description="Filter points until this date")
    page: int = Field(1, ge=1, description="Page number")
    limit: int = Field(10, ge=1, le=100, description="Number of entries per page")
    includeTeams: bool = Field(False, description="Include team rankings")


class LeaderboardResponse(BaseModel):
    """Response for leaderboard data"""
    entries: List[LeaderboardEntryResponse]
    total: int
    page: int
    limit: int
    totalPages: int
    dateRange: Optional[str] = None  # Human readable date range


class PointAwardRequest(BaseModel):
    """Request to award points for module completion"""
    submissionForModuleId: int
    points: int = Field(..., ge=0, description="Points to award (must be non-negative)")
    description: Optional[str] = Field(None, description="Optional description for the award")


class PointAwardResponse(BaseModel):
    """Response for point award operation"""
    transactionId: int
    solverUserId: int
    pointsAwarded: int
    newTotalPoints: int
    moduleTitle: str
    projectTitle: str
    awardedAt: datetime
