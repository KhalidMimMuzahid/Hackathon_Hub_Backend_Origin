from pydantic import BaseModel



# title = Column(String(255), nullable=False)
# description = Column(Text, nullable=False)
# photoUrl = Column(String(255), nullable=True)
# category = Column(String(100), nullable=False)
# supportEmail = Column(String(100), nullable=False)
# privacy = Column(Enum(ProjectPrivacy), nullable=False, default=ProjectPrivacy.public)
# difficultyLevel = Column(Enum(DifficultyLevel), nullable=False)
# points = Column(Integer, nullable=False, default=0)
# keywords = Column(ARRAY(String), default=[])
# notePinnedForModules = Column(Text, nullable=True)




from pydantic import BaseModel, Field
from enum import Enum
from typing import Optional, List
from fastapi import UploadFile

class ProjectPrivacy(Enum):
    public = "public"
    private = "private"

class DifficultyLevel(Enum):
    easy = "easy"
    medium = "medium"
    hard = "hard"





# class ProjectCreateRequest(BaseModel):
#     title: str = Field(..., min_length=3, max_length=100)
#     description: str = Field(..., min_length=10)
#     thumbnailPhoto: Optional[UploadFile] = None  # For FastAPI file uploads
#     category: str
#     supportEmail: str
#     privacy: str = Field(..., pattern="^(public|private)$") 
#     difficultyLevel: str = Field(..., pattern="^(easy|medium|hard)$")  
#     points: int = Field(..., ge=0)
#     keywords: Optional[List[str]] = Field(default_factory=list)
#     notePinnedForModules: Optional[str] = Field(None, max_length=500)
