from fastapi import APIRouter, Depends, Request, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from datetime import datetime

from app.database import get_db
from app.utils.get_auth import get_auth
from app.responses.models import Response
from app.responses.handler import create_response
from app.exceptions.models import CustomError

from app.modules.pointTransactions.schemas import (
    PointTransactionListRequest,
    PointTransactionListResponse,
    LeaderboardRequest,
    LeaderboardResponse,
    UserPointSummaryResponse
)
from app.modules.pointTransactions.services import (
    get_user_point_transactions,
    get_leaderboard
)

# Create router
point_transactions_router = APIRouter()


@point_transactions_router.get("/my-transactions", response_model=Response[PointTransactionListResponse])
async def get_my_point_transactions(
    request: Request,
    db: AsyncSession = Depends(get_db),
    transaction_type: Optional[str] = Query(None, description="Filter by transaction type"),
    module_id: Optional[int] = Query(None, description="Filter by module ID"),
    project_id: Optional[int] = Query(None, description="Filter by project ID"),
    start_date: Optional[datetime] = Query(None, description="Filter from this date"),
    end_date: Optional[datetime] = Query(None, description="Filter until this date"),
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(10, ge=1, le=100, description="Items per page")
):
    """
    Get current user's point transaction history
    """
    auth = get_auth(request)
    user_id = int(auth["id"])
    
    # Build request object
    list_request = PointTransactionListRequest(
        transactionType=transaction_type,
        moduleId=module_id,
        projectId=project_id,
        startDate=start_date,
        endDate=end_date,
        page=page,
        limit=limit
    )
    
    try:
        result = await get_user_point_transactions(db, user_id, list_request)
        return create_response(result=result, message="Transactions retrieved successfully")
    except Exception as e:
        raise CustomError(status_code=500, message=f"Failed to get transactions: {str(e)}")


@point_transactions_router.get("/user/{user_id}/transactions", response_model=Response[PointTransactionListResponse])
async def get_user_transactions(
    user_id: int,
    request: Request,
    db: AsyncSession = Depends(get_db),
    transaction_type: Optional[str] = Query(None, description="Filter by transaction type"),
    module_id: Optional[int] = Query(None, description="Filter by module ID"),
    project_id: Optional[int] = Query(None, description="Filter by project ID"),
    start_date: Optional[datetime] = Query(None, description="Filter from this date"),
    end_date: Optional[datetime] = Query(None, description="Filter until this date"),
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(10, ge=1, le=100, description="Items per page")
):
    """
    Get specific user's point transaction history (admin/judge access)
    """
    auth = get_auth(request)
    
    # For now, allow any authenticated user to view transactions
    # In production, you might want to restrict this to admins/judges
    
    # Build request object
    list_request = PointTransactionListRequest(
        transactionType=transaction_type,
        moduleId=module_id,
        projectId=project_id,
        startDate=start_date,
        endDate=end_date,
        page=page,
        limit=limit
    )
    
    try:
        result = await get_user_point_transactions(db, user_id, list_request)
        return create_response(result=result, message="User transactions retrieved successfully")
    except Exception as e:
        raise CustomError(status_code=500, message=f"Failed to get transactions: {str(e)}")


@point_transactions_router.get("/leaderboard", response_model=Response[LeaderboardResponse])
async def get_leaderboard_data(
    db: AsyncSession = Depends(get_db),
    start_date: Optional[datetime] = Query(None, description="Filter points from this date"),
    end_date: Optional[datetime] = Query(None, description="Filter points until this date"),
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(10, ge=1, le=100, description="Entries per page"),
    include_teams: bool = Query(False, description="Include team rankings")
):
    """
    Get leaderboard data with optional time filtering
    """
    # Build request object
    leaderboard_request = LeaderboardRequest(
        startDate=start_date,
        endDate=end_date,
        page=page,
        limit=limit,
        includeTeams=include_teams
    )
    
    try:
        result = await get_leaderboard(db, leaderboard_request)
        return create_response(result=result, message="Leaderboard retrieved successfully")
    except Exception as e:
        raise CustomError(status_code=500, message=f"Failed to get leaderboard: {str(e)}")


@point_transactions_router.get("/leaderboard/top", response_model=Response[LeaderboardResponse])
async def get_top_leaderboard(
    db: AsyncSession = Depends(get_db),
    limit: int = Query(10, ge=1, le=50, description="Number of top entries to return")
):
    """
    Get top entries from the all-time leaderboard
    """
    leaderboard_request = LeaderboardRequest(
        page=1,
        limit=limit,
        includeTeams=False
    )
    
    try:
        result = await get_leaderboard(db, leaderboard_request)
        return create_response(result=result, message="Top leaderboard retrieved successfully")
    except Exception as e:
        raise CustomError(status_code=500, message=f"Failed to get top leaderboard: {str(e)}")


@point_transactions_router.get("/stats/summary", response_model=Response[UserPointSummaryResponse])
async def get_my_point_summary(
    request: Request,
    db: AsyncSession = Depends(get_db)
):
    """
    Get current user's point summary statistics
    """
    auth = get_auth(request)
    user_id = int(auth["id"])
    
    try:
        # This would need to be implemented in services
        # For now, return a placeholder
        summary = {
            "userId": user_id,
            "userName": auth.get("userName", "Unknown"),
            "totalPoints": 0,
            "totalTransactions": 0,
            "pointsFromModules": 0,
            "pointsFromProjects": 0,
            "pointsFromBonuses": 0,
            "pointsFromPenalties": 0,
            "pointsFromAdjustments": 0,
            "lastTransactionAt": None
        }
        return create_response(result=summary, message="Point summary retrieved successfully")
    except Exception as e:
        raise CustomError(status_code=500, message=f"Failed to get point summary: {str(e)}")
