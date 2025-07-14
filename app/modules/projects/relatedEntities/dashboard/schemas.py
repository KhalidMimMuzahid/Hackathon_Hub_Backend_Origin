from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime

class SolverInfo(BaseModel):
    id: Optional[int] = None
    name: str
    userName: str
    photoUrl: Optional[str] = None
    email: Optional[str] = None

class SubmissionProgress(BaseModel):
    completedModules: int
    totalModules: int
    percentage: float

class ModuleSubmissionSummary(BaseModel):
    id: int
    moduleId: int
    moduleTitle: str
    status: str
    point: Optional[int] = None
    maxPoints: int
    createdAt: datetime
    updatedAt: Optional[datetime] = None

class ProjectSubmissionSummary(BaseModel):
    id: int
    userId: int
    solver: SolverInfo
    status: str
    point: Optional[int] = None
    createdAt: datetime
    updatedAt: Optional[datetime] = None
    progress: SubmissionProgress
    moduleSubmissions: List[ModuleSubmissionSummary]

class ProjectInfo(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    createdByUserId: int
    createdAt: datetime
    totalModules: int

class ModuleInfo(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    points: int
    submissionsCount: int

class DashboardStatistics(BaseModel):
    totalSubmissions: int
    pendingReview: int
    approved: int
    rejected: int
    uniqueSolvers: int

class ProjectSolutionsDashboardResponse(BaseModel):
    project: ProjectInfo
    submissions: List[ProjectSubmissionSummary]
    statistics: DashboardStatistics
    modules: List[ModuleInfo]

class SubmittalSubmissionDetail(BaseModel):
    id: int
    submittalId: int
    submissionText: Optional[str] = None
    submissionLink: Optional[str] = None
    submissionFile: Optional[str] = None
    createdAt: datetime
    updatedAt: Optional[datetime] = None

class ModuleSubmissionDetail(BaseModel):
    id: int
    moduleId: int
    moduleTitle: str
    moduleDescription: Optional[str] = None
    status: str
    point: Optional[int] = None
    maxPoints: int
    createdAt: datetime
    updatedAt: Optional[datetime] = None
    submittalSubmissions: List[SubmittalSubmissionDetail]

class SubmissionDetail(BaseModel):
    id: int
    projectId: int
    userId: int
    status: str
    point: Optional[int] = None
    createdAt: datetime
    updatedAt: Optional[datetime] = None

class SubmissionDetailsResponse(BaseModel):
    submission: SubmissionDetail
    project: ProjectInfo
    solver: SolverInfo
    moduleSubmissions: List[ModuleSubmissionDetail]

class ProjectStatisticsResponse(BaseModel):
    totalSubmissions: int
    pendingSubmissions: int
    approvedSubmissions: int
    rejectedSubmissions: int
    uniqueSolvers: int
    averageScore: float

class DashboardFilterRequest(BaseModel):
    status: Optional[str] = None  # "pending", "approved", "rejected"
    solverId: Optional[int] = None
    moduleId: Optional[int] = None
    sortBy: Optional[str] = "createdAt"  # "createdAt", "point", "status"
    sortOrder: Optional[str] = "desc"  # "asc", "desc"
    limit: Optional[int] = 50
    offset: Optional[int] = 0
