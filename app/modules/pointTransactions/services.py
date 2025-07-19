from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, desc, asc
from sqlalchemy.orm import selectinload, joinedload
from typing import Optional, List, Dict, Any
from datetime import datetime

from app.modules.pointTransactions.models import PointTransaction, TransactionType
from app.modules.pointTransactions.schemas import (
    PointTransactionCreateRequest,
    PointTransactionListRequest,
    LeaderboardRequest,
    PointAwardRequest
)
from app.modules.users.models import User
from app.modules.projects.models import Project
from app.modules.projects.relatedEntities.modules.models import Module
from app.modules.submissions.submissionForModule.models import SubmissionForModule
from app.exceptions.models import CustomError


async def create_point_transaction(
    db: AsyncSession,
    transaction_data: PointTransactionCreateRequest
) -> PointTransaction:
    """
    Create a new point transaction and update user's total points
    """
    # print("___________________________________________: inside create_point_transaction")
    # print("___________________________________________: transaction_data:\n", transaction_data.model_dump())

    # Verify user exists
    user_result = await db.execute(
        select(User).where(User.id == transaction_data.userId)
    )
    user = user_result.scalar_one_or_none()
    if not user:
        raise CustomError(status_code=404, message="User not found")

    # Verify awarding user exists (if provided)
    if transaction_data.awardedByUserId:
        awarding_user_result = await db.execute(
            select(User).where(User.id == transaction_data.awardedByUserId)
        )
        awarding_user = awarding_user_result.scalar_one_or_none()
        if not awarding_user:
            raise CustomError(status_code=404, message="Awarding user not found")

    # Calculate balance changes
    previous_balance = user.points or 0
    new_balance = previous_balance + transaction_data.points

    # Ensure points don't go negative
    if new_balance < 0:
        new_balance = 0

    # Create the transaction
    from app.modules.pointTransactions.models import TransactionStatus
    transaction = PointTransaction(
        points=transaction_data.points,
        transactionType=transaction_data.transactionType,
        status=TransactionStatus.completed,
        description=transaction_data.description,
        userId=transaction_data.userId,
        awardedByUserId=transaction_data.awardedByUserId,
        moduleId=transaction_data.moduleId,
        projectId=transaction_data.projectId,
        submissionForModuleId=transaction_data.submissionForModuleId,
        previousBalance=previous_balance,
        newBalance=new_balance
    )

    db.add(transaction)

    # Update user's total points
    user.points = new_balance

    await db.commit()
    await db.refresh(transaction)


    # print("___________________________________________: User:\n")
    # print(user)
    # print("user point: ", user.points)
    return transaction


async def award_points_for_module_completion(
    db: AsyncSession,
    submission_for_module_id: int,
    points: int,
    judge_user_id: int,
    description: Optional[str] = None
) -> Dict[str, Any]:
    """
    Award points for module completion and create transaction record
    """
    # print("______________________________________________inside award_points_for_module_completion")
    # Get submission details with related data
    submission_result = await db.execute(
        select(SubmissionForModule)
        .options(
            joinedload(SubmissionForModule.user_rel),
            joinedload(SubmissionForModule.module_rel),
            joinedload(SubmissionForModule.project_rel)
        )
        .where(SubmissionForModule.id == submission_for_module_id)
    )
    submission = submission_result.scalar_one_or_none()
    
    if not submission:
        raise CustomError(status_code=404, message="Submission not found")

    # print(f"______________________________________________submission found: ID={submission.id}, user={submission.user}, module={submission.module}, project={submission.project}")

    # Create the transaction
    transaction = None
    transaction_id = None

    try:
        # Create transaction data
        transaction_data = PointTransactionCreateRequest(
            points=points,
            transactionType=TransactionType.module_completion,
            description=description or f"Module completion: {submission.module_rel.title if submission.module_rel else 'Unknown Module'}",
            userId=submission.user,  # Updated to use correct column name
            awardedByUserId=judge_user_id,
            moduleId=submission.module,
            projectId=submission.project,
            submissionForModuleId=submission_for_module_id
        )

        # print(f"Creating point transaction with data: {transaction_data}")
        transaction = await create_point_transaction(db, transaction_data)
        transaction_id = transaction.id
        print(f"Point transaction created successfully with ID: {transaction_id}")

    except Exception as e:
        # print(f"Error creating transaction: {e}")
        # print(f"Transaction data was: {transaction_data if 'transaction_data' in locals() else 'Not created'}")
        # Don't raise error, just log it and continue without transaction
        transaction_id = None
    
    if not transaction:
        raise CustomError(status_code=500, message="Failed to create transaction")
    # print(f"______________________________________________transaction created: ID={transaction.id}, points={transaction.points}")

    # Get updated user data
    user_result = await db.execute(
        select(User).where(User.id == submission.user)
    )
    user = user_result.scalar_one()

    return {
        "transactionId": transaction_id,
        "solverUserId": user.id,
        "pointsAwarded": points,
        "newTotalPoints": user.points,
        "moduleTitle": submission.module_rel.title if submission.module_rel else "Unknown Module",
        "projectTitle": submission.project_rel.title if submission.project_rel else "Unknown Project",
        "awardedAt": transaction.createdAt if transaction else None
    }


async def get_user_point_transactions(
    db: AsyncSession,
    user_id: int,
    request: PointTransactionListRequest
) -> Dict[str, Any]:
    """
    Get point transactions for a specific user with filtering and pagination
    """
    # Build base query
    query = select(PointTransaction).where(PointTransaction.userId == user_id)
    
    # Apply filters
    if request.transactionType:
        query = query.where(PointTransaction.transactionType == request.transactionType)
    
    if request.moduleId:
        query = query.where(PointTransaction.moduleId == request.moduleId)
    
    if request.projectId:
        query = query.where(PointTransaction.projectId == request.projectId)
    
    if request.startDate:
        query = query.where(PointTransaction.createdAt >= request.startDate)
    
    if request.endDate:
        query = query.where(PointTransaction.createdAt <= request.endDate)
    
    # Get total count
    count_result = await db.execute(
        select(func.count()).select_from(query.subquery())
    )
    total = count_result.scalar()
    
    # Apply pagination and ordering
    query = query.order_by(desc(PointTransaction.createdAt))
    query = query.offset((request.page - 1) * request.limit).limit(request.limit)
    
    # Execute query with joins for details
    query = query.options(
        joinedload(PointTransaction.awardedBy),
        joinedload(PointTransaction.module),
        joinedload(PointTransaction.project)
    )
    
    result = await db.execute(query)
    transactions = result.scalars().all()
    
    return {
        "transactions": transactions,
        "total": total,
        "page": request.page,
        "limit": request.limit,
        "totalPages": (total + request.limit - 1) // request.limit
    }


async def get_leaderboard(
    db: AsyncSession,
    request: LeaderboardRequest
) -> Dict[str, Any]:
    """
    Get leaderboard data with optional time filtering
    """
    if request.startDate or request.endDate:
        # Time-filtered leaderboard based on transactions
        return await get_time_filtered_leaderboard(db, request)
    else:
        # All-time leaderboard based on user.points
        return await get_all_time_leaderboard(db, request)


async def get_all_time_leaderboard(
    db: AsyncSession,
    request: LeaderboardRequest
) -> Dict[str, Any]:
    """
    Get all-time leaderboard based on user.points
    """
    # Build query for users with points > 0
    query = select(User).where(User.points > 0)
    
    # Get total count
    count_result = await db.execute(
        select(func.count()).select_from(query.subquery())
    )
    total = count_result.scalar()
    
    # Apply ordering and pagination
    query = query.order_by(desc(User.points), asc(User.id))
    query = query.offset((request.page - 1) * request.limit).limit(request.limit)
    
    result = await db.execute(query)
    users = result.scalars().all()
    
    # Build leaderboard entries with ranks
    entries = []
    base_rank = (request.page - 1) * request.limit + 1
    
    for i, user in enumerate(users):
        # Get last transaction date
        last_transaction_result = await db.execute(
            select(PointTransaction.createdAt)
            .where(PointTransaction.userId == user.id)
            .order_by(desc(PointTransaction.createdAt))
            .limit(1)
        )
        last_transaction = last_transaction_result.scalar_one_or_none()

        # Get total transactions count
        transaction_count_result = await db.execute(
            select(func.count())
            .where(PointTransaction.userId == user.id)
        )
        transaction_count = transaction_count_result.scalar()
        
        entries.append({
            "rank": base_rank + i,
            "userId": user.id,
            "userName": user.userName,
            "name": user.name,
            "photoUrl": user.photoUrl,
            "points": user.points,
            "rankLevel": user.rankLevel,
            "totalTransactions": transaction_count,
            "lastActivityAt": last_transaction
        })
    
    return {
        "entries": entries,
        "total": total,
        "page": request.page,
        "limit": request.limit,
        "totalPages": (total + request.limit - 1) // request.limit,
        "dateRange": "All time"
    }


async def get_time_filtered_leaderboard(
    db: AsyncSession,
    request: LeaderboardRequest
) -> Dict[str, Any]:
    """
    Get time-filtered leaderboard based on point transactions within date range
    """
    # Build query for transactions within date range
    transaction_query = select(
        PointTransaction.userId,
        func.sum(PointTransaction.points).label('total_points'),
        func.count(PointTransaction.id).label('transaction_count'),
        func.max(PointTransaction.createdAt).label('last_activity')
    ).group_by(PointTransaction.userId)

    # Apply date filters
    if request.startDate:
        transaction_query = transaction_query.where(PointTransaction.createdAt >= request.startDate)

    if request.endDate:
        transaction_query = transaction_query.where(PointTransaction.createdAt <= request.endDate)

    # Only include users with positive points in the period
    transaction_query = transaction_query.having(func.sum(PointTransaction.points) > 0)

    # Order by total points descending
    transaction_query = transaction_query.order_by(desc(func.sum(PointTransaction.points)))

    # Get total count
    count_subquery = transaction_query.subquery()
    count_result = await db.execute(
        select(func.count()).select_from(count_subquery)
    )
    total = count_result.scalar()

    # Apply pagination
    transaction_query = transaction_query.offset((request.page - 1) * request.limit).limit(request.limit)

    # Execute query
    result = await db.execute(transaction_query)
    transaction_data = result.all()

    # Get user details for the results
    user_ids = [row.userId for row in transaction_data]
    if not user_ids:
        return {
            "entries": [],
            "total": 0,
            "page": request.page,
            "limit": request.limit,
            "totalPages": 0,
            "dateRange": f"{request.startDate or 'Beginning'} to {request.endDate or 'Now'}"
        }

    users_result = await db.execute(
        select(User).where(User.id.in_(user_ids))
    )
    users = {user.id: user for user in users_result.scalars().all()}

    # Build leaderboard entries
    entries = []
    base_rank = (request.page - 1) * request.limit + 1

    for i, row in enumerate(transaction_data):
        user = users.get(row.userId)
        if user:
            entries.append({
                "rank": base_rank + i,
                "userId": user.id,
                "userName": user.userName,
                "name": user.name,
                "photoUrl": user.photoUrl,
                "points": int(row.total_points),
                "rankLevel": user.rankLevel,
                "totalTransactions": int(row.transaction_count),
                "lastActivityAt": row.last_activity
            })

    # Format date range
    date_range = "All time"
    if request.startDate and request.endDate:
        date_range = f"{request.startDate.strftime('%Y-%m-%d')} to {request.endDate.strftime('%Y-%m-%d')}"
    elif request.startDate:
        date_range = f"From {request.startDate.strftime('%Y-%m-%d')}"
    elif request.endDate:
        date_range = f"Until {request.endDate.strftime('%Y-%m-%d')}"

    return {
        "entries": entries,
        "total": total,
        "page": request.page,
        "limit": request.limit,
        "totalPages": (total + request.limit - 1) // request.limit,
        "dateRange": date_range
    }
