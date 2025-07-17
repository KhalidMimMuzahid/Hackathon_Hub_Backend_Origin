#!/usr/bin/env python3
"""
Migration script to create point transactions for existing approved submissions
and update user points accordingly.

This script should be run once to migrate existing data to the new point transaction system.
"""

import asyncio
import sys
import os
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update

# Add the app directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.database import get_db
from app.modules.pointTransactions.models import PointTransaction, TransactionType
from app.modules.pointTransactions.services import create_point_transaction
from app.modules.pointTransactions.schemas import PointTransactionCreateRequest
from app.modules.users.models import User
from app.modules.submissions.submissionForModule.models import SubmissionForModule


async def migrate_existing_approved_submissions():
    """
    Migrate existing approved submissions to create point transactions
    and update user points
    """
    print("🚀 Starting migration of existing approved submissions...")
    
    async for db in get_db():
        try:
            # Get all approved submissions that have points > 0
            approved_submissions_result = await db.execute(
                select(SubmissionForModule)
                .where(SubmissionForModule.status == "approved")
                .where(SubmissionForModule.point > 0)
            )
            approved_submissions = approved_submissions_result.scalars().all()
            
            print(f"📊 Found {len(approved_submissions)} approved submissions with points")
            
            if not approved_submissions:
                print("✅ No approved submissions found. Migration complete.")
                return
            
            migrated_count = 0
            total_points_awarded = 0
            
            for submission in approved_submissions:
                try:
                    # Check if a point transaction already exists for this submission
                    existing_transaction_result = await db.execute(
                        select(PointTransaction)
                        .where(PointTransaction.submissionForModuleId == submission.id)
                    )
                    existing_transaction = existing_transaction_result.scalar_one_or_none()
                    
                    if existing_transaction:
                        print(f"⏭️  Skipping submission {submission.id} - transaction already exists")
                        continue
                    
                    # Get user information
                    user_result = await db.execute(
                        select(User).where(User.id == submission.user)
                    )
                    user = user_result.scalar_one_or_none()
                    
                    if not user:
                        print(f"⚠️  Warning: User {submission.user} not found for submission {submission.id}")
                        continue
                    
                    # Create point transaction
                    transaction_data = PointTransactionCreateRequest(
                        points=submission.point,
                        transactionType=TransactionType.module_completion,
                        description=f"Migration: Module completion (Submission ID: {submission.id})",
                        userId=submission.user,  # Updated to match new schema
                        awardedByUserId=None,  # System migration
                        moduleId=submission.module,
                        projectId=submission.project,
                        submissionForModuleId=submission.id
                    )
                    
                    # Create the transaction (this will also update user points)
                    transaction = await create_point_transaction(db, transaction_data)
                    
                    migrated_count += 1
                    total_points_awarded += submission.point
                    
                    print(f"✅ Migrated submission {submission.id}: {submission.point} points to user @{user.userName}")
                    
                except Exception as e:
                    print(f"❌ Error migrating submission {submission.id}: {str(e)}")
                    continue
            
            print(f"\n🎉 Migration completed!")
            print(f"   Migrated submissions: {migrated_count}")
            print(f"   Total points awarded: {total_points_awarded}")
            
            # Show updated user points
            users_with_points_result = await db.execute(
                select(User.userName, User.points)
                .where(User.points > 0)
                .order_by(User.points.desc())
            )
            users_with_points = users_with_points_result.all()
            
            if users_with_points:
                print(f"\n📈 Users with points after migration:")
                for username, points in users_with_points:
                    print(f"   @{username}: {points} points")
            
        except Exception as e:
            print(f"❌ Migration failed: {str(e)}")
            raise


async def verify_migration():
    """
    Verify that the migration was successful
    """
    print("\n🔍 Verifying migration...")
    
    async for db in get_db():
        # Check point transactions
        transactions_result = await db.execute(
            select(PointTransaction).order_by(PointTransaction.createdAt.desc()).limit(5)
        )
        transactions = transactions_result.scalars().all()
        
        print(f"📊 Point transactions in database: {len(transactions)}")
        
        # Check users with points
        users_result = await db.execute(
            select(User.userName, User.points)
            .where(User.points > 0)
            .order_by(User.points.desc())
        )
        users = users_result.all()
        
        print(f"👥 Users with points: {len(users)}")
        for username, points in users:
            print(f"   @{username}: {points} points")
        
        # Check if leaderboard would work
        if users:
            print("✅ Leaderboard should now show data!")
        else:
            print("⚠️  No users with points found")


async def main():
    """
    Main migration function
    """
    print("🔄 Point Transaction Migration Tool")
    print("=" * 50)
    
    try:
        await migrate_existing_approved_submissions()
        await verify_migration()
        print("\n✅ Migration completed successfully!")
        return True
    except Exception as e:
        print(f"\n❌ Migration failed: {str(e)}")
        return False


if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)
