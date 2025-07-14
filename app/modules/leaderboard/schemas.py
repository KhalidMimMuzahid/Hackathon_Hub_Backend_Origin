from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class LeaderboardEntryResponse(BaseModel):
    id: int
    userId: int
    userName: str
    name: str
    photoUrl: Optional[str] = None
    totalPoints: int
    projectCompletionPoints: int
    moduleCompletionPoints: int
    bonusPoints: int
    projectsCompleted: int
    modulesCompleted: int
    averageScore: Optional[int] = None
    globalRank: Optional[int] = None
    monthlyRank: Optional[int] = None
    weeklyRank: Optional[int] = None
    lastActivityAt: Optional[datetime] = None
    isActive: bool

    class Config:
        from_attributes = True

class LeaderboardResponse(BaseModel):
    entries: List[LeaderboardEntryResponse]
    totalEntries: int
    currentPage: int
    totalPages: int
    hasNext: bool
    hasPrev: bool

class LeaderboardFilterRequest(BaseModel):
    timeframe: Optional[str] = "all_time"  # all_time, monthly, weekly
    limit: Optional[int] = 50
    offset: Optional[int] = 0
    includeInactive: Optional[bool] = False

class UserRankResponse(BaseModel):
    userId: int
    userName: str
    name: str
    photoUrl: Optional[str] = None
    totalPoints: int
    globalRank: Optional[int] = None
    monthlyRank: Optional[int] = None
    weeklyRank: Optional[int] = None
    projectsCompleted: int
    modulesCompleted: int
    averageScore: Optional[int] = None
    lastActivityAt: Optional[datetime] = None

    class Config:
        from_attributes = True

class PublicProfileResponse(BaseModel):
    userId: int
    userName: str
    name: str
    photoUrl: Optional[str] = None
    bio: Optional[str] = None
    totalPoints: int
    globalRank: Optional[int] = None
    projectsCompleted: int
    modulesCompleted: int
    averageScore: Optional[int] = None
    joinedAt: datetime
    lastActivityAt: Optional[datetime] = None
    recentAchievements: List[dict] = []
    topProjects: List[dict] = []

    class Config:
        from_attributes = True
