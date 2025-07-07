from datetime import datetime
from pydantic import BaseModel
from typing import Optional




class ArrangementCreateRequest(BaseModel):
    projectId: int
    eventStartsOn: datetime
    eventEndsOn: datetime
    eventLocation: str
    latitude: Optional[int] = None
    longitude: Optional[int] = None
    publishedOn: datetime
    expiredOn: Optional[datetime] = None
    class Config:
        orm_mode = True


class ArrangementCreateResponse(BaseModel):
    id: int
    projectId: int
    eventStartsOn: datetime
    eventEndsOn: datetime
    eventLocation: str
    latitude: Optional[int] = None
    longitude: Optional[int] = None
    publishedOn: datetime
    expiredOn: Optional[datetime] = None
    createdAt: datetime
    updatedAt: Optional[datetime] = None
    class Config:
        orm_mode = True
        extra = "ignore"

class ArrangementGetResponse(ArrangementCreateResponse):
    pass