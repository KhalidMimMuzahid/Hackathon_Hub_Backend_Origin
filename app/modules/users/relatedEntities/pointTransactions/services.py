from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, desc, func
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from .models import PointTransaction, TransactionType, TransactionStatus
from .schemas import (
    PointTransactionCreateRequest,
    PointTransactionCreateResponse,
    PointTransactionListResponse,
    UserPointSummaryResponse
)
from app.modules.users.models import User
from app.modules.projects.models import Project
from app.modules.projects.relatedEntities.modules.models import Module
from app.modules.users.services import get_user_by_id
from app.modules.leaderboard.models import LeaderboardEntry

def create_point_transaction(
    db: Session, 
    request: PointTransactionCreateRequest, 
    awarded_by_user_id: int
) -> PointTransactionCreateResponse:
    """
    Create a new point transaction
    Only admins and project creators can create manual transactions
    """
    # Get the user
    user = get_user_by_id(db, request.userId)
    if not user:
        raise ValueError("User not found")
    
    # Get the awarding user
    awarded_by_user = get_user_by_id(db, awarded_by_user_id)
    if not awarded_by_user:
        raise ValueError("Awarding user not found")
    
    # Check permissions for manual transactions
    if request.transactionType == TransactionType.manual_adjustment:
        if awarded_by_user.role != "admin":
            raise ValueError("Only admins can create manual point adjustments")
    
    # Calculate balances
    previous_balance = user.points or 0
    new_balance = previous_balance + request.points
    
    # Validate new balance
    if new_balance < 0:
        raise ValueError("Transaction would result in negative balance")
    
    # Create the transaction
    transaction = PointTransaction(
        userId=request.userId,
        points=request.points,
        transactionType=request.transactionType,
        status=TransactionStatus.completed,
        projectId=request.projectId,
        moduleId=request.moduleId,
        submissionForProjectId=request.submissionForProjectId,
        submissionForModuleId=request.submissionForModuleId,
        description=request.description,
        awardedByUserId=awarded_by_user_id,
        previousBalance=previous_balance,
        newBalance=new_balance
    )
    
    db.add(transaction)
    
    # Update user's total points
    user.points = new_balance
    
    # Update leaderboard entry
    leaderboard_entry = db.query(LeaderboardEntry).filter(
        LeaderboardEntry.userId == request.userId
    ).first()
    
    if not leaderboard_entry:
        # Create new leaderboard entry
        leaderboard_entry = LeaderboardEntry(
            userId=request.userId,
            totalPoints=new_balance,
            projectCompletionPoints=request.points if request.transactionType == TransactionType.project_completion and request.points > 0 else 0,
            moduleCompletionPoints=request.points if request.transactionType == TransactionType.module_completion and request.points > 0 else 0,
            bonusPoints=request.points if request.transactionType == TransactionType.bonus_award and request.points > 0 else 0,
            lastActivityAt=datetime.utcnow()
        )
        db.add(leaderboard_entry)
    else:
        # Update existing entry
        leaderboard_entry.totalPoints = new_balance
        leaderboard_entry.lastActivityAt = datetime.utcnow()
        
        if request.points > 0:
            if request.transactionType == TransactionType.project_completion:
                leaderboard_entry.projectCompletionPoints += request.points
                leaderboard_entry.projectsCompleted += 1
            elif request.transactionType == TransactionType.module_completion:
                leaderboard_entry.moduleCompletionPoints += request.points
                leaderboard_entry.modulesCompleted += 1
            elif request.transactionType == TransactionType.bonus_award:
                leaderboard_entry.bonusPoints += request.points
    
    db.commit()
    db.refresh(transaction)
    
    return PointTransactionCreateResponse.from_orm(transaction)

def get_user_transactions(
    db: Session, 
    user_id: int, 
    limit: int = 50, 
    offset: int = 0,
    transaction_type: Optional[TransactionType] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None
) -> List[PointTransactionListResponse]:
    """
    Get user's point transactions with filtering
    """
    query = db.query(PointTransaction).filter(PointTransaction.userId == user_id)
    
    # Apply filters
    if transaction_type:
        query = query.filter(PointTransaction.transactionType == transaction_type)
    
    if start_date:
        query = query.filter(PointTransaction.createdAt >= start_date)
    
    if end_date:
        query = query.filter(PointTransaction.createdAt <= end_date)
    
    # Order by creation date (newest first)
    query = query.order_by(desc(PointTransaction.createdAt))
    
    # Apply pagination
    transactions = query.offset(offset).limit(limit).all()
    
    # Build response with related data
    result = []
    for transaction in transactions:
        project_title = None
        module_title = None
        awarded_by_name = None
        
        if transaction.projectId:
            project = db.query(Project).filter(Project.id == transaction.projectId).first()
            project_title = project.title if project else None
        
        if transaction.moduleId:
            module = db.query(Module).filter(Module.id == transaction.moduleId).first()
            module_title = module.title if module else None
        
        if transaction.awardedByUserId:
            awarded_by = get_user_by_id(db, transaction.awardedByUserId)
            awarded_by_name = awarded_by.name if awarded_by else None
        
        result.append(PointTransactionListResponse(
            id=transaction.id,
            userId=transaction.userId,
            points=transaction.points,
            transactionType=transaction.transactionType,
            status=transaction.status,
            projectId=transaction.projectId,
            projectTitle=project_title,
            moduleId=transaction.moduleId,
            moduleTitle=module_title,
            description=transaction.description,
            awardedByUserId=transaction.awardedByUserId,
            awardedByName=awarded_by_name,
            previousBalance=transaction.previousBalance,
            newBalance=transaction.newBalance,
            createdAt=transaction.createdAt
        ))
    
    return result

def get_user_point_summary(db: Session, user_id: int) -> UserPointSummaryResponse:
    """
    Get user's point summary with breakdown by transaction type
    """
    user = get_user_by_id(db, user_id)
    if not user:
        raise ValueError("User not found")
    
    # Get transaction summary
    project_points = db.query(func.sum(PointTransaction.points)).filter(
        and_(
            PointTransaction.userId == user_id,
            PointTransaction.transactionType == TransactionType.project_completion,
            PointTransaction.status == TransactionStatus.completed
        )
    ).scalar() or 0
    
    module_points = db.query(func.sum(PointTransaction.points)).filter(
        and_(
            PointTransaction.userId == user_id,
            PointTransaction.transactionType == TransactionType.module_completion,
            PointTransaction.status == TransactionStatus.completed
        )
    ).scalar() or 0
    
    bonus_points = db.query(func.sum(PointTransaction.points)).filter(
        and_(
            PointTransaction.userId == user_id,
            PointTransaction.transactionType == TransactionType.bonus_award,
            PointTransaction.status == TransactionStatus.completed
        )
    ).scalar() or 0
    
    total_transactions = db.query(PointTransaction).filter(
        PointTransaction.userId == user_id
    ).count()
    
    last_transaction = db.query(PointTransaction).filter(
        PointTransaction.userId == user_id
    ).order_by(desc(PointTransaction.createdAt)).first()
    
    return UserPointSummaryResponse(
        userId=user_id,
        totalPoints=user.points or 0,
        projectCompletionPoints=project_points,
        moduleCompletionPoints=module_points,
        bonusPoints=bonus_points,
        totalTransactions=total_transactions,
        lastTransactionAt=last_transaction.createdAt if last_transaction else None
    )

def get_transactions_by_timeframe(
    db: Session,
    user_id: int,
    timeframe: str = "all_time"  # "weekly", "monthly", "yearly", "all_time"
) -> List[PointTransactionListResponse]:
    """
    Get user transactions filtered by timeframe
    """
    now = datetime.utcnow()
    start_date = None
    
    if timeframe == "weekly":
        start_date = now - timedelta(weeks=1)
    elif timeframe == "monthly":
        start_date = now - timedelta(days=30)
    elif timeframe == "yearly":
        start_date = now - timedelta(days=365)
    # all_time has no start_date filter
    
    return get_user_transactions(
        db=db,
        user_id=user_id,
        start_date=start_date,
        limit=100  # Higher limit for timeframe queries
    )

def reverse_transaction(db: Session, transaction_id: int, admin_user_id: int, reason: str) -> bool:
    """
    Reverse a point transaction (admin only)
    """
    # Get the admin user
    admin_user = get_user_by_id(db, admin_user_id)
    if not admin_user or admin_user.role != "admin":
        raise ValueError("Only admins can reverse transactions")
    
    # Get the original transaction
    original_transaction = db.query(PointTransaction).filter(
        PointTransaction.id == transaction_id
    ).first()
    
    if not original_transaction:
        raise ValueError("Transaction not found")
    
    if original_transaction.status == TransactionStatus.reversed:
        raise ValueError("Transaction is already reversed")
    
    # Get the user
    user = get_user_by_id(db, original_transaction.userId)
    if not user:
        raise ValueError("User not found")
    
    # Calculate new balance
    current_balance = user.points or 0
    new_balance = current_balance - original_transaction.points
    
    if new_balance < 0:
        raise ValueError("Reversal would result in negative balance")
    
    # Create reversal transaction
    reversal_transaction = PointTransaction(
        userId=original_transaction.userId,
        points=-original_transaction.points,  # Negative of original
        transactionType=TransactionType.manual_adjustment,
        status=TransactionStatus.completed,
        projectId=original_transaction.projectId,
        moduleId=original_transaction.moduleId,
        submissionForProjectId=original_transaction.submissionForProjectId,
        submissionForModuleId=original_transaction.submissionForModuleId,
        description=f"Reversal of transaction #{transaction_id}: {reason}",
        awardedByUserId=admin_user_id,
        previousBalance=current_balance,
        newBalance=new_balance
    )
    
    db.add(reversal_transaction)
    
    # Mark original transaction as reversed
    original_transaction.status = TransactionStatus.reversed
    
    # Update user's points
    user.points = new_balance
    
    # Update leaderboard entry
    leaderboard_entry = db.query(LeaderboardEntry).filter(
        LeaderboardEntry.userId == original_transaction.userId
    ).first()
    
    if leaderboard_entry:
        leaderboard_entry.totalPoints = new_balance
        
        # Adjust specific point categories
        if original_transaction.points > 0:
            if original_transaction.transactionType == TransactionType.project_completion:
                leaderboard_entry.projectCompletionPoints = max(0, leaderboard_entry.projectCompletionPoints - original_transaction.points)
                leaderboard_entry.projectsCompleted = max(0, leaderboard_entry.projectsCompleted - 1)
            elif original_transaction.transactionType == TransactionType.module_completion:
                leaderboard_entry.moduleCompletionPoints = max(0, leaderboard_entry.moduleCompletionPoints - original_transaction.points)
                leaderboard_entry.modulesCompleted = max(0, leaderboard_entry.modulesCompleted - 1)
            elif original_transaction.transactionType == TransactionType.bonus_award:
                leaderboard_entry.bonusPoints = max(0, leaderboard_entry.bonusPoints - original_transaction.points)
    
    db.commit()
    return True
