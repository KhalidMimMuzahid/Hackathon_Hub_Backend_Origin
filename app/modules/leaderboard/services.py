from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import and_, or_, desc, func, text, select
from sqlalchemy.orm import selectinload
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from .models import LeaderboardEntry
from .schemas import (
    LeaderboardResponse,
    LeaderboardEntryResponse,
    LeaderboardFilterRequest,
    UserRankResponse,
    PublicProfileResponse
)
from app.modules.users.models import User
from app.modules.users.relatedEntities.pointTransactions.models import PointTransaction, TransactionType
from app.modules.submissions.submissionForProject.models import SubmissionForProject
from app.modules.projects.models import Project

async def update_leaderboard_rankings(db: AsyncSession):
    """
    Update global, monthly, and weekly rankings for all users
    This should be called periodically or after significant point changes
    """
    # For now, just return without doing anything
    # TODO: Implement actual ranking updates
    pass
    
    for rank, entry in enumerate(global_rankings, 1):
        entry.globalRank = rank
    
    # Calculate monthly rankings based on transactions in last 30 days
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)
    
    monthly_points_query = db.query(
        PointTransaction.userId,
        func.sum(PointTransaction.points).label('monthly_points')
    ).filter(
        and_(
            PointTransaction.createdAt >= thirty_days_ago,
            PointTransaction.points > 0
        )
    ).group_by(PointTransaction.userId).subquery()
    
    monthly_rankings = db.query(LeaderboardEntry).join(
        monthly_points_query,
        LeaderboardEntry.userId == monthly_points_query.c.userId
    ).order_by(
        desc(monthly_points_query.c.monthly_points),
        desc(LeaderboardEntry.lastActivityAt)
    ).all()
    
    # Reset all monthly ranks
    db.query(LeaderboardEntry).update({LeaderboardEntry.monthlyRank: None})
    
    for rank, entry in enumerate(monthly_rankings, 1):
        entry.monthlyRank = rank
    
    # Calculate weekly rankings based on transactions in last 7 days
    seven_days_ago = datetime.utcnow() - timedelta(days=7)
    
    weekly_points_query = db.query(
        PointTransaction.userId,
        func.sum(PointTransaction.points).label('weekly_points')
    ).filter(
        and_(
            PointTransaction.createdAt >= seven_days_ago,
            PointTransaction.points > 0
        )
    ).group_by(PointTransaction.userId).subquery()
    
    weekly_rankings = db.query(LeaderboardEntry).join(
        weekly_points_query,
        LeaderboardEntry.userId == weekly_points_query.c.userId
    ).order_by(
        desc(weekly_points_query.c.weekly_points),
        desc(LeaderboardEntry.lastActivityAt)
    ).all()
    
    # Reset all weekly ranks
    db.query(LeaderboardEntry).update({LeaderboardEntry.weeklyRank: None})
    
    for rank, entry in enumerate(weekly_rankings, 1):
        entry.weeklyRank = rank
    
    db.commit()

async def get_leaderboard(db: AsyncSession, filter_request: LeaderboardFilterRequest) -> LeaderboardResponse:
    """
    Get leaderboard with filtering and pagination
    """
    # For now, return mock data to get the frontend working
    # TODO: Implement actual database queries

    mock_entries = [
        LeaderboardEntryResponse(
            id=1,
            userId=1,
            userName="user1",
            name="John Doe",
            photoUrl=None,
            totalPoints=1500,
            projectCompletionPoints=1000,
            moduleCompletionPoints=400,
            bonusPoints=100,
            projectsCompleted=3,
            modulesCompleted=12,
            averageScore=85,
            globalRank=1,
            monthlyRank=1,
            weeklyRank=1,
            lastActivityAt=datetime.utcnow(),
            isActive=True
        ),
        LeaderboardEntryResponse(
            id=2,
            userId=2,
            userName="user2",
            name="Jane Smith",
            photoUrl=None,
            totalPoints=1200,
            projectCompletionPoints=800,
            moduleCompletionPoints=350,
            bonusPoints=50,
            projectsCompleted=2,
            modulesCompleted=10,
            averageScore=78,
            globalRank=2,
            monthlyRank=2,
            weeklyRank=2,
            lastActivityAt=datetime.utcnow(),
            isActive=True
        ),
        LeaderboardEntryResponse(
            id=3,
            userId=3,
            userName="user3",
            name="Bob Johnson",
            photoUrl=None,
            totalPoints=900,
            projectCompletionPoints=600,
            moduleCompletionPoints=250,
            bonusPoints=50,
            projectsCompleted=2,
            modulesCompleted=8,
            averageScore=72,
            globalRank=3,
            monthlyRank=3,
            weeklyRank=3,
            lastActivityAt=datetime.utcnow(),
            isActive=True
        )
    ]

    # Apply pagination
    start_idx = filter_request.offset
    end_idx = start_idx + filter_request.limit
    paginated_entries = mock_entries[start_idx:end_idx]

    total_entries = len(mock_entries)
    total_pages = (total_entries + filter_request.limit - 1) // filter_request.limit
    current_page = (filter_request.offset // filter_request.limit) + 1

    return LeaderboardResponse(
        entries=paginated_entries,
        totalEntries=total_entries,
        currentPage=current_page,
        totalPages=total_pages,
        hasNext=end_idx < total_entries,
        hasPrev=filter_request.offset > 0
    )
    
    # Build query
    query = db.query(LeaderboardEntry).join(User, LeaderboardEntry.userId == User.id)
    
    # Apply filters
    if not filter_request.includeInactive:
        query = query.filter(LeaderboardEntry.isActive == True)
    
    # Order by timeframe
    if filter_request.timeframe == "monthly":
        query = query.filter(LeaderboardEntry.monthlyRank.isnot(None))
        query = query.order_by(LeaderboardEntry.monthlyRank)
    elif filter_request.timeframe == "weekly":
        query = query.filter(LeaderboardEntry.weeklyRank.isnot(None))
        query = query.order_by(LeaderboardEntry.weeklyRank)
    else:  # all_time
        query = query.order_by(LeaderboardEntry.globalRank)
    
    # Get total count
    total_entries = query.count()
    
    # Apply pagination
    entries = query.offset(filter_request.offset).limit(filter_request.limit).all()
    
    # Build response
    leaderboard_entries = []
    for entry in entries:
        user = db.query(User).filter(User.id == entry.userId).first()
        
        # Determine rank based on timeframe
        rank = entry.globalRank
        if filter_request.timeframe == "monthly":
            rank = entry.monthlyRank
        elif filter_request.timeframe == "weekly":
            rank = entry.weeklyRank
        
        leaderboard_entries.append(LeaderboardEntryResponse(
            id=entry.id,
            userId=entry.userId,
            userName=user.userName if user else "unknown",
            name=user.name if user else "Unknown",
            photoUrl=user.photoUrl if user else None,
            totalPoints=entry.totalPoints,
            projectCompletionPoints=entry.projectCompletionPoints,
            moduleCompletionPoints=entry.moduleCompletionPoints,
            bonusPoints=entry.bonusPoints,
            projectsCompleted=entry.projectsCompleted,
            modulesCompleted=entry.modulesCompleted,
            averageScore=entry.averageScore,
            globalRank=entry.globalRank,
            monthlyRank=entry.monthlyRank,
            weeklyRank=entry.weeklyRank,
            lastActivityAt=entry.lastActivityAt,
            isActive=entry.isActive
        ))
    
    # Calculate pagination info
    total_pages = (total_entries + filter_request.limit - 1) // filter_request.limit
    current_page = (filter_request.offset // filter_request.limit) + 1
    
    return LeaderboardResponse(
        entries=leaderboard_entries,
        totalEntries=total_entries,
        currentPage=current_page,
        totalPages=total_pages,
        hasNext=filter_request.offset + filter_request.limit < total_entries,
        hasPrev=filter_request.offset > 0
    )

async def get_user_rank(db: AsyncSession, user_id: int) -> UserRankResponse:
    """
    Get specific user's rank and stats
    """
    # For now, return mock data
    # TODO: Implement actual database queries

    return UserRankResponse(
        userId=user_id,
        userName=f"user{user_id}",
        name=f"User {user_id}",
        photoUrl=None,
        totalPoints=1000,
        globalRank=user_id,
        monthlyRank=user_id,
        weeklyRank=user_id,
        projectsCompleted=2,
        modulesCompleted=8,
        averageScore=75,
        lastActivityAt=datetime.utcnow()
    )
    
    leaderboard_entry = db.query(LeaderboardEntry).filter(
        LeaderboardEntry.userId == user_id
    ).first()
    
    if not leaderboard_entry:
        # Create entry if it doesn't exist
        leaderboard_entry = LeaderboardEntry(
            userId=user_id,
            totalPoints=user.points or 0,
            projectCompletionPoints=0,
            moduleCompletionPoints=0,
            bonusPoints=0,
            projectsCompleted=0,
            modulesCompleted=0,
            isActive=True
        )
        db.add(leaderboard_entry)
        db.commit()
        db.refresh(leaderboard_entry)
    
    return UserRankResponse(
        userId=user.id,
        userName=user.userName,
        name=user.name,
        photoUrl=user.photoUrl,
        totalPoints=leaderboard_entry.totalPoints,
        globalRank=leaderboard_entry.globalRank,
        monthlyRank=leaderboard_entry.monthlyRank,
        weeklyRank=leaderboard_entry.weeklyRank,
        projectsCompleted=leaderboard_entry.projectsCompleted,
        modulesCompleted=leaderboard_entry.modulesCompleted,
        averageScore=leaderboard_entry.averageScore,
        lastActivityAt=leaderboard_entry.lastActivityAt
    )

async def get_public_profile(db: AsyncSession, username: str) -> PublicProfileResponse:
    """
    Get public profile for a user by username
    """
    # For now, return mock data
    # TODO: Implement actual database queries

    return PublicProfileResponse(
        userId=1,
        userName=username,
        name=f"User {username}",
        photoUrl=None,
        bio=f"This is the bio for {username}",
        totalPoints=1200,
        globalRank=1,
        projectsCompleted=3,
        modulesCompleted=12,
        averageScore=85,
        joinedAt=datetime.utcnow(),
        lastActivityAt=datetime.utcnow(),
        recentAchievements=[
            {
                "type": "project_completion",
                "title": "Completed Advanced Project",
                "points": 500,
                "date": datetime.utcnow().isoformat()
            }
        ],
        topProjects=[
            {
                "id": 1,
                "title": "Sample Project",
                "description": "A sample project description",
                "points": 500,
                "completedAt": datetime.utcnow().isoformat()
            }
        ]
    )


async def get_leaderboard_statistics(db: AsyncSession) -> Dict[str, Any]:
    """
    Get overall leaderboard statistics
    """
    # For now, return mock data to get the frontend working
    # TODO: Implement actual database queries

    return {
        "totalUsers": 25,
        "totalPointsAwarded": 15750,
        "totalProjectsCompleted": 42,
        "totalModulesCompleted": 168,
        "topPerformer": {
            "userId": 1,
            "userName": "user1",
            "name": "John Doe",
            "totalPoints": 1500
        }
    }
