from pydantic import BaseModel
from datetime import datetime
from enum import Enum
from typing import Optional, List

class ProjectPrivacy(Enum):
    public = "public"
    private = "private"

class DifficultyLevel(Enum):
    easy = "easy"
    medium = "medium"
    hard = "hard"


class ProjectCreateRequest(BaseModel):
    title: str
    description: str
    category: str
    supportEmail: str
    privacy: ProjectPrivacy
    difficultyLevel: DifficultyLevel
    points: int
    keywords: Optional[List[str]] = None
    notePinnedForModules: Optional[str] = None
    thumbnailPhoto: Optional[str] = None
    createdByUserId: int
    
    @classmethod
    def validate_keywords(cls, v: Optional[List[str]]) -> Optional[List[str]]:
        if v is not None and not isinstance(v, list):
            raise ValueError("keywords must be a list of strings")
        return v

class ProjectCreateResponse(BaseModel):
    id: int
    title: str
    description: str
    photoUrl: Optional[str] = None
    category: str
    supportEmail: str
    privacy: str
    difficultyLevel: str
    points: int
    keywords: Optional[List[str]] = None
    notePinnedForModules: Optional[str] = None
    createdByUserId: int
    createdAt: datetime
    updatedAt: Optional[datetime] = None

    class Config:
        orm_mode = True
        extra = "ignore"  # This will ignore any extra fields


class ProjectUpdateResponse(ProjectCreateResponse):
    pass
class ProjectGetResponse(ProjectCreateResponse):
    pass

class ProjectListItem(BaseModel):
    id: int
    title: str
    description: str
    photoUrl: Optional[str] = None
    category: str
    privacy: str
    difficultyLevel: str
    points: int
    keywords: Optional[List[str]] = None
    createdByUserId: int
    createdAt: datetime

    # Additional fields for listing
    moduleCount: Optional[int] = 0
    isStarted: Optional[bool] = False
    canStart: Optional[bool] = True

    class Config:
        orm_mode = True

class ProjectsListResponse(BaseModel):
    projects: List[ProjectListItem]
    total: int
    page: int
    limit: int
    totalPages: int

class ProjectFilterRequest(BaseModel):
    category: Optional[str] = None
    privacy: Optional[ProjectPrivacy] = None
    difficultyLevel: Optional[DifficultyLevel] = None
    createdByUserId: Optional[int] = None
    keyword: Optional[str] = None
    page: int = 1
    limit: int = 10