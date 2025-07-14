from fastapi import APIRouter, Depends, Request, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional, Dict, Any
from app.database import get_db
from app.utils.get_auth import get_auth
from app.responses.models import Response
from app.responses.handler import create_response
from app.exceptions.models import CustomError
from .services import (
    get_leaderboard,
    get_user_rank,
    get_public_profile,
    get_leaderboard_statistics,
    update_leaderboard_rankings
)
from .schemas import (
    LeaderboardFilterRequest,
    LeaderboardResponse,
    UserRankResponse,
    PublicProfileResponse
)

router = APIRouter(prefix="/leaderboard", tags=["Leaderboard"])

@router.get("/", response_model=Response[LeaderboardResponse])
async def get_leaderboard_endpoint(
    timeframe: str = Query("all_time", description="Timeframe: all_time, monthly, weekly"),
    limit: int = Query(50, description="Number of entries to return"),
    offset: int = Query(0, description="Number of entries to skip"),
    includeInactive: bool = Query(False, description="Include inactive users"),
    db: AsyncSession = Depends(get_db)
):
    """
    Get leaderboard with filtering and pagination
    """
    try:
        filter_request = LeaderboardFilterRequest(
            timeframe=timeframe,
            limit=limit,
            offset=offset,
            includeInactive=includeInactive
        )

        result = await get_leaderboard(db, filter_request)
        return create_response(
            result=result,
            message="Leaderboard retrieved successfully"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/statistics")
async def get_leaderboard_statistics_endpoint(
    db: AsyncSession = Depends(get_db)
):
    """
    Get overall leaderboard statistics
    """
    try:
        result = await get_leaderboard_statistics(db)
        return create_response(
            result=result,
            message="Leaderboard statistics retrieved successfully"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/my-rank", response_model=Response[UserRankResponse])
async def get_my_rank_endpoint(
    request: Request,
    db: AsyncSession = Depends(get_db)
):
    """
    Get current user's rank and stats
    """
    try:
        auth = get_auth(request)
        if not auth:
            raise HTTPException(status_code=401, detail="Authentication required")

        result = await get_user_rank(db, int(auth["id"]))
        return create_response(
            result=result,
            message="User rank retrieved successfully"
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/user/{user_id}/rank", response_model=Response[UserRankResponse])
async def get_user_rank_endpoint(
    user_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Get specific user's rank and stats
    """
    try:
        result = await get_user_rank(db, user_id)
        return create_response(
            result=result,
            message="User rank retrieved successfully"
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/profile/{username}", response_model=Response[PublicProfileResponse])
async def get_public_profile_endpoint(
    username: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get public profile for a user by username
    """
    try:
        result = await get_public_profile(db, username)
        return create_response(
            result=result,
            message="Public profile retrieved successfully"
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/update-rankings")
async def update_rankings_endpoint(
    request: Request,
    db: AsyncSession = Depends(get_db)
):
    """
    Manually trigger leaderboard rankings update
    """
    try:
        auth = get_auth(request)
        if not auth:
            raise HTTPException(status_code=401, detail="Authentication required")

        # Only allow admins to manually update rankings
        if auth.get("role") != "admin":
            raise HTTPException(status_code=403, detail="Admin access required")

        await update_leaderboard_rankings(db)
        await db.commit()

        return create_response(
            result={"updated": True},
            message="Leaderboard rankings updated successfully"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Keep the test endpoint for debugging
@router.get("/test")
async def test_leaderboard_endpoint():
    """
    Test endpoint to verify leaderboard router is working
    """
    return {"message": "Leaderboard system is ready for implementation"}


