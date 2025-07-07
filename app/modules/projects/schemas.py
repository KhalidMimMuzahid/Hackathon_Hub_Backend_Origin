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
