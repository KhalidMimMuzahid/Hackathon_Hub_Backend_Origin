from pydantic import BaseModel, validator
from typing import Optional, List, Dict
from datetime import datetime

class ScoreModuleRequest(BaseModel):
    moduleSubmissionId: int
    points: int
    feedback: Optional[str] = None
    
    @validator('points')
    def validate_points(cls, v):
        if v < 0:
            raise ValueError('Points cannot be negative')
        return v

class ModuleSubmissionScore(BaseModel):
    id: int
    moduleId: int
    status: str
    point: Optional[int] = None
    maxPoints: int
    updatedAt: Optional[datetime] = None

class ProjectSubmissionScore(BaseModel):
    id: int
    status: str
    point: Optional[int] = None
    updatedAt: Optional[datetime] = None

class ScoreModuleResponse(BaseModel):
    moduleSubmission: ModuleSubmissionScore
    projectSubmission: ProjectSubmissionScore
    pointsAwarded: int
    feedback: Optional[str] = None

class BulkScoreRequest(BaseModel):
    projectSubmissionId: int
    moduleScores: Dict[int, int]  # module_id -> points
    overallFeedback: Optional[str] = None
    
    @validator('moduleScores')
    def validate_module_scores(cls, v):
        for module_id, points in v.items():
            if points < 0:
                raise ValueError(f'Points for module {module_id} cannot be negative')
        return v

class BulkScoreModuleResult(BaseModel):
    moduleId: Optional[int] = None
    moduleSubmission: Optional[ModuleSubmissionScore] = None
    projectSubmission: Optional[ProjectSubmissionScore] = None
    pointsAwarded: Optional[int] = None
    feedback: Optional[str] = None
    error: Optional[str] = None

class BulkScoreResponse(BaseModel):
    projectSubmissionId: int
    totalPointsAwarded: int
    moduleResults: List[BulkScoreModuleResult]
    overallFeedback: Optional[str] = None

class RequirementInfo(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    type: str
    fileUrl: Optional[str] = None

class SubmittalInfo(BaseModel):
    id: int
    title: str
    type: str
    requirementNo: int

class SubmittalSubmissionInfo(BaseModel):
    id: int
    submittalId: int
    submissionText: Optional[str] = None
    submissionLink: Optional[str] = None
    submissionFile: Optional[str] = None
    createdAt: datetime

class ScoringModuleSubmission(BaseModel):
    id: int
    moduleId: int
    status: str
    point: Optional[int] = None
    createdAt: datetime
    updatedAt: Optional[datetime] = None

class ScoringModuleInfo(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    points: int

class ScoringProjectInfo(BaseModel):
    id: int
    title: str
    description: Optional[str] = None

class ScoringSolverInfo(BaseModel):
    id: int
    name: str
    userName: str
    photoUrl: Optional[str] = None

class ModuleSubmissionForScoringResponse(BaseModel):
    moduleSubmission: ScoringModuleSubmission
    module: ScoringModuleInfo
    project: ScoringProjectInfo
    solver: ScoringSolverInfo
    requirements: List[RequirementInfo]
    submittals: List[SubmittalInfo]
    submittalSubmissions: List[SubmittalSubmissionInfo]

class ScoringHistoryEntry(BaseModel):
    id: int
    moduleSubmissionId: int
    moduleTitle: str
    solverName: str
    points: int
    maxPoints: int
    scoredAt: datetime
    scoredBy: str
    feedback: Optional[str] = None

class ScoringHistoryResponse(BaseModel):
    entries: List[ScoringHistoryEntry]
    totalEntries: int
    currentPage: int
    totalPages: int
