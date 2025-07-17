import pytest
import asyncio
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.main import app
from app.database import get_db
from app.modules.pointTransactions.models import PointTransaction, TransactionType
from app.modules.pointTransactions.services import (
    create_point_transaction,
    award_points_for_module_completion,
    get_leaderboard
)
from app.modules.pointTransactions.schemas import (
    PointTransactionCreateRequest,
    LeaderboardRequest
)
from app.modules.users.models import User
from app.modules.projects.models import Project
from app.modules.projects.relatedEntities.modules.models import Module
from app.modules.submissions.submissionForModule.models import SubmissionForModule


class TestPointTransactionSystem:
    """
    Comprehensive test suite for the point transaction system
    """

    @pytest.fixture
    async def db_session(self):
        """Get database session for testing"""
        async for session in get_db():
            yield session

    @pytest.fixture
    async def test_users(self, db_session: AsyncSession):
        """Create test users"""
        # Create solver user
        solver = User(
            name="Test Solver",
            userName="testsolver",
            email="solver@test.com",
            phone="1234567890",
            role="user",
            points=0
        )
        db_session.add(solver)
        
        # Create judge user
        judge = User(
            name="Test Judge",
            userName="testjudge",
            email="judge@test.com",
            phone="1234567891",
            role="judge",
            points=0
        )
        db_session.add(judge)
        
        await db_session.commit()
        await db_session.refresh(solver)
        await db_session.refresh(judge)
        
        return {"solver": solver, "judge": judge}

    @pytest.fixture
    async def test_project_and_module(self, db_session: AsyncSession, test_users):
        """Create test project and module"""
        project = Project(
            title="Test Project",
            description="Test project for point transactions",
            category="test",
            supportEmail="test@example.com",
            privacy="public",
            difficultyLevel="easy",
            points=1000,
            createdByUserId=test_users["judge"].id
        )
        db_session.add(project)
        await db_session.commit()
        await db_session.refresh(project)
        
        module = Module(
            projectId=project.id,
            title="Test Module",
            description="Test module for point transactions",
            category="standard",
            points=100,
            module_no=1
        )
        db_session.add(module)
        await db_session.commit()
        await db_session.refresh(module)
        
        return {"project": project, "module": module}

    async def test_create_point_transaction(self, db_session: AsyncSession, test_users):
        """Test creating a basic point transaction"""
        transaction_data = PointTransactionCreateRequest(
            points=50,
            transactionType=TransactionType.bonus_award,
            description="Test bonus award",
            solverUserId=test_users["solver"].id,
            judgeUserId=test_users["judge"].id
        )
        
        # Create transaction
        transaction = await create_point_transaction(db_session, transaction_data)
        
        # Verify transaction was created
        assert transaction.id is not None
        assert transaction.points == 50
        assert transaction.transactionType == TransactionType.bonus_award
        assert transaction.solverUserId == test_users["solver"].id
        assert transaction.judgeUserId == test_users["judge"].id
        
        # Verify user points were updated
        await db_session.refresh(test_users["solver"])
        assert test_users["solver"].points == 50

    async def test_module_completion_point_award(
        self, 
        db_session: AsyncSession, 
        test_users, 
        test_project_and_module
    ):
        """Test awarding points for module completion"""
        # Create a submission for module
        submission = SubmissionForModule(
            user_id=test_users["solver"].id,
            module=test_project_and_module["module"].id,
            project=test_project_and_module["project"].id,
            status="pending"
        )
        db_session.add(submission)
        await db_session.commit()
        await db_session.refresh(submission)
        
        # Award points for module completion
        result = await award_points_for_module_completion(
            db=db_session,
            submission_for_module_id=submission.id,
            points=75,
            judge_user_id=test_users["judge"].id,
            description="Module completed successfully"
        )
        
        # Verify result
        assert result["pointsAwarded"] == 75
        assert result["solverUserId"] == test_users["solver"].id
        assert result["newTotalPoints"] == 75
        assert result["transactionId"] is not None
        
        # Verify transaction was created
        transaction_result = await db_session.execute(
            select(PointTransaction).where(PointTransaction.id == result["transactionId"])
        )
        transaction = transaction_result.scalar_one()
        
        assert transaction.points == 75
        assert transaction.transactionType == TransactionType.module_completion
        assert transaction.solverUserId == test_users["solver"].id
        assert transaction.judgeUserId == test_users["judge"].id
        assert transaction.submissionForModuleId == submission.id

    async def test_leaderboard_generation(self, db_session: AsyncSession, test_users):
        """Test leaderboard generation with point transactions"""
        # Create multiple transactions for different users
        transactions = [
            PointTransactionCreateRequest(
                points=100,
                transactionType=TransactionType.module_completion,
                solverUserId=test_users["solver"].id,
                judgeUserId=test_users["judge"].id
            ),
            PointTransactionCreateRequest(
                points=50,
                transactionType=TransactionType.bonus_award,
                solverUserId=test_users["solver"].id,
                judgeUserId=test_users["judge"].id
            ),
            PointTransactionCreateRequest(
                points=75,
                transactionType=TransactionType.module_completion,
                solverUserId=test_users["judge"].id,
                judgeUserId=test_users["judge"].id
            ),
        ]
        
        for transaction_data in transactions:
            await create_point_transaction(db_session, transaction_data)
        
        # Get leaderboard
        leaderboard_request = LeaderboardRequest(page=1, limit=10)
        leaderboard = await get_leaderboard(db_session, leaderboard_request)
        
        # Verify leaderboard
        assert len(leaderboard["entries"]) >= 2
        
        # Check that solver is ranked higher (150 points vs 75 points)
        solver_entry = next(
            (entry for entry in leaderboard["entries"] if entry["userId"] == test_users["solver"].id),
            None
        )
        judge_entry = next(
            (entry for entry in leaderboard["entries"] if entry["userId"] == test_users["judge"].id),
            None
        )
        
        assert solver_entry is not None
        assert judge_entry is not None
        assert solver_entry["rank"] < judge_entry["rank"]  # Lower rank number = higher position
        assert solver_entry["points"] == 150
        assert judge_entry["points"] == 75

    async def test_negative_points_handling(self, db_session: AsyncSession, test_users):
        """Test handling of negative point transactions"""
        # First, give user some points
        await create_point_transaction(
            db_session,
            PointTransactionCreateRequest(
                points=100,
                transactionType=TransactionType.bonus_award,
                solverUserId=test_users["solver"].id,
                judgeUserId=test_users["judge"].id
            )
        )
        
        # Then deduct points
        await create_point_transaction(
            db_session,
            PointTransactionCreateRequest(
                points=-30,
                transactionType=TransactionType.penalty_deduction,
                solverUserId=test_users["solver"].id,
                judgeUserId=test_users["judge"].id
            )
        )
        
        # Verify user points
        await db_session.refresh(test_users["solver"])
        assert test_users["solver"].points == 70

    async def test_points_cannot_go_negative(self, db_session: AsyncSession, test_users):
        """Test that user points cannot go below zero"""
        # Try to deduct more points than user has
        await create_point_transaction(
            db_session,
            PointTransactionCreateRequest(
                points=-50,
                transactionType=TransactionType.penalty_deduction,
                solverUserId=test_users["solver"].id,
                judgeUserId=test_users["judge"].id
            )
        )
        
        # Verify user points don't go negative
        await db_session.refresh(test_users["solver"])
        assert test_users["solver"].points == 0

    async def test_transaction_audit_trail(self, db_session: AsyncSession, test_users):
        """Test that all transactions are properly recorded for audit"""
        # Create multiple transactions
        transaction_data = [
            (50, TransactionType.module_completion),
            (25, TransactionType.bonus_award),
            (-10, TransactionType.penalty_deduction),
            (30, TransactionType.manual_adjustment),
        ]
        
        for points, transaction_type in transaction_data:
            await create_point_transaction(
                db_session,
                PointTransactionCreateRequest(
                    points=points,
                    transactionType=transaction_type,
                    solverUserId=test_users["solver"].id,
                    judgeUserId=test_users["judge"].id
                )
            )
        
        # Verify all transactions are recorded
        transactions_result = await db_session.execute(
            select(PointTransaction)
            .where(PointTransaction.solverUserId == test_users["solver"].id)
            .order_by(PointTransaction.createdAt)
        )
        transactions = transactions_result.scalars().all()
        
        assert len(transactions) == 4
        assert [t.points for t in transactions] == [50, 25, -10, 30]
        assert [t.transactionType for t in transactions] == [
            TransactionType.module_completion,
            TransactionType.bonus_award,
            TransactionType.penalty_deduction,
            TransactionType.manual_adjustment,
        ]
        
        # Verify final user points
        await db_session.refresh(test_users["solver"])
        assert test_users["solver"].points == 95  # 50 + 25 - 10 + 30


# API Integration Tests
class TestPointTransactionAPI:
    """Test the API endpoints for point transactions"""

    @pytest.fixture
    async def client(self):
        """Create test client"""
        async with AsyncClient(app=app, base_url="http://test") as ac:
            yield ac

    async def test_leaderboard_endpoint(self, client: AsyncClient):
        """Test the leaderboard API endpoint"""
        response = await client.get("/api/v1/point-transactions/leaderboard")
        
        # Should return 200 even if no data
        assert response.status_code in [200, 401]  # 401 if auth required
        
        if response.status_code == 200:
            data = response.json()
            assert "data" in data
            assert "entries" in data["data"]
            assert "total" in data["data"]

    async def test_top_leaderboard_endpoint(self, client: AsyncClient):
        """Test the top leaderboard API endpoint"""
        response = await client.get("/api/v1/point-transactions/leaderboard/top?limit=5")
        
        assert response.status_code in [200, 401]  # 401 if auth required
        
        if response.status_code == 200:
            data = response.json()
            assert "data" in data
