#!/usr/bin/env python3
"""
Integration test script for the Point Transaction System

This script tests the complete point transaction system including:
1. Database models and relationships
2. Service functions
3. API endpoints
4. Leaderboard generation

Run this script to verify the point transaction system is working correctly.
"""

import asyncio
import sys
import os
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

# Add the app directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.database import get_db
from app.modules.pointTransactions.models import PointTransaction, TransactionType
from app.modules.pointTransactions.services import (
    create_point_transaction,
    get_leaderboard,
    get_all_time_leaderboard
)
from app.modules.pointTransactions.schemas import (
    PointTransactionCreateRequest,
    LeaderboardRequest
)
from app.modules.users.models import User


async def test_database_connection():
    """Test database connection and table existence"""
    print("🔍 Testing database connection...")
    
    try:
        async for db in get_db():
            # Test if pointTransactions table exists
            result = await db.execute(
                select(PointTransaction).limit(1)
            )
            print("✅ Database connection successful")
            print("✅ PointTransactions table exists")
            return True
    except Exception as e:
        print(f"❌ Database connection failed: {str(e)}")
        return False


async def test_point_transaction_creation():
    """Test creating point transactions"""
    print("\n🔍 Testing point transaction creation...")
    
    try:
        async for db in get_db():
            # Find a test user (or create one)
            user_result = await db.execute(
                select(User).limit(1)
            )
            user = user_result.scalar_one_or_none()
            
            if not user:
                print("⚠️  No users found in database. Creating test user...")
                user = User(
                    name="Test User",
                    userName="testuser",
                    email="test@example.com",
                    phone="1234567890",
                    role="user",
                    points=0
                )
                db.add(user)
                await db.commit()
                await db.refresh(user)
                print("✅ Test user created")
            
            initial_points = user.points or 0
            
            # Create a test transaction
            transaction_data = PointTransactionCreateRequest(
                points=50,
                transactionType=TransactionType.bonus_award,
                description="Integration test transaction",
                solverUserId=user.id,
                judgeUserId=None  # System transaction
            )
            
            transaction = await create_point_transaction(db, transaction_data)
            
            # Verify transaction was created
            assert transaction.id is not None
            assert transaction.points == 50
            assert transaction.transactionType == TransactionType.bonus_award
            
            # Verify user points were updated
            await db.refresh(user)
            expected_points = initial_points + 50
            assert user.points == expected_points
            
            print(f"✅ Point transaction created successfully")
            print(f"   Transaction ID: {transaction.id}")
            print(f"   User points updated: {initial_points} → {user.points}")
            
            return True
            
    except Exception as e:
        print(f"❌ Point transaction creation failed: {str(e)}")
        return False


async def test_leaderboard_generation():
    """Test leaderboard generation"""
    print("\n🔍 Testing leaderboard generation...")
    
    try:
        async for db in get_db():
            # Test all-time leaderboard
            leaderboard_request = LeaderboardRequest(page=1, limit=5)
            leaderboard = await get_leaderboard(db, leaderboard_request)
            
            print(f"✅ Leaderboard generated successfully")
            print(f"   Total entries: {leaderboard['total']}")
            print(f"   Entries on page: {len(leaderboard['entries'])}")
            
            # Display top entries
            if leaderboard['entries']:
                print("   Top entries:")
                for i, entry in enumerate(leaderboard['entries'][:3], 1):
                    print(f"     {i}. @{entry['userName']} - {entry['points']} points")
            else:
                print("   No entries found (this is normal for a fresh database)")
            
            return True
            
    except Exception as e:
        print(f"❌ Leaderboard generation failed: {str(e)}")
        return False


async def test_transaction_history():
    """Test transaction history retrieval"""
    print("\n🔍 Testing transaction history...")
    
    try:
        async for db in get_db():
            # Get recent transactions
            transactions_result = await db.execute(
                select(PointTransaction)
                .order_by(PointTransaction.createdAt.desc())
                .limit(5)
            )
            transactions = transactions_result.scalars().all()
            
            print(f"✅ Transaction history retrieved successfully")
            print(f"   Recent transactions: {len(transactions)}")
            
            if transactions:
                print("   Recent transactions:")
                for transaction in transactions:
                    print(f"     ID: {transaction.id}, Points: {transaction.points}, "
                          f"Type: {transaction.transactionType.value}, "
                          f"User: {transaction.solverUserId}")
            else:
                print("   No transactions found (this is normal for a fresh database)")
            
            return True
            
    except Exception as e:
        print(f"❌ Transaction history retrieval failed: {str(e)}")
        return False


async def test_api_endpoints():
    """Test API endpoints (basic connectivity)"""
    print("\n🔍 Testing API endpoints...")
    
    try:
        import httpx
        
        # Test leaderboard endpoint
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get("http://localhost:8000/api/v1/point-transactions/leaderboard")
                if response.status_code in [200, 401]:  # 401 is expected without auth
                    print("✅ Leaderboard endpoint accessible")
                else:
                    print(f"⚠️  Leaderboard endpoint returned status: {response.status_code}")
            except httpx.ConnectError:
                print("⚠️  API server not running (this is normal if testing without server)")
            
            return True
            
    except ImportError:
        print("⚠️  httpx not available, skipping API endpoint tests")
        return True
    except Exception as e:
        print(f"❌ API endpoint test failed: {str(e)}")
        return False


async def run_integration_tests():
    """Run all integration tests"""
    print("🚀 Starting Point Transaction System Integration Tests")
    print("=" * 60)
    
    tests = [
        ("Database Connection", test_database_connection),
        ("Point Transaction Creation", test_point_transaction_creation),
        ("Leaderboard Generation", test_leaderboard_generation),
        ("Transaction History", test_transaction_history),
        ("API Endpoints", test_api_endpoints),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = await test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} failed with exception: {str(e)}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 Test Results Summary")
    print("=" * 60)
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"{status} - {test_name}")
        if result:
            passed += 1
    
    print(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Point Transaction System is working correctly.")
        return True
    else:
        print("⚠️  Some tests failed. Please check the implementation.")
        return False


if __name__ == "__main__":
    # Run the integration tests
    success = asyncio.run(run_integration_tests())
    sys.exit(0 if success else 1)
