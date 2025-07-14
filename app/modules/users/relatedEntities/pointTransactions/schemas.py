from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from .models import TransactionType, TransactionStatus

class PointTransactionCreateRequest(BaseModel):
    userId: int
    points: int
    transactionType: TransactionType
    projectId: Optional[int] = None
    moduleId: Optional[int] = None
    submissionForProjectId: Optional[int] = None
    submissionForModuleId: Optional[int] = None
    description: Optional[str] = None

class PointTransactionCreateResponse(BaseModel):
    id: int
    userId: int
    points: int
    transactionType: TransactionType
    status: TransactionStatus
    projectId: Optional[int] = None
    moduleId: Optional[int] = None
    submissionForProjectId: Optional[int] = None
    submissionForModuleId: Optional[int] = None
    description: Optional[str] = None
    awardedByUserId: Optional[int] = None
    previousBalance: int
    newBalance: int
    createdAt: datetime
    updatedAt: Optional[datetime] = None

    class Config:
        from_attributes = True

class PointTransactionGetResponse(PointTransactionCreateResponse):
    pass

class PointTransactionListResponse(BaseModel):
    id: int
    userId: int
    points: int
    transactionType: TransactionType
    status: TransactionStatus
    projectId: Optional[int] = None
    projectTitle: Optional[str] = None
    moduleId: Optional[int] = None
    moduleTitle: Optional[str] = None
    description: Optional[str] = None
    awardedByUserId: Optional[int] = None
    awardedByName: Optional[str] = None
    previousBalance: int
    newBalance: int
    createdAt: datetime

    class Config:
        from_attributes = True

class UserPointSummaryResponse(BaseModel):
    userId: int
    totalPoints: int
    projectCompletionPoints: int
    moduleCompletionPoints: int
    bonusPoints: int
    totalTransactions: int
    lastTransactionAt: Optional[datetime] = None

    class Config:
        from_attributes = True
