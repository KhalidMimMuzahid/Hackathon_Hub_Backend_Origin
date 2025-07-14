#!/usr/bin/env python3
"""
Script to remove all judges for project ID 3
"""
import asyncio
import sys
import os

# Add the app directory to Python path
sys.path.append('/app')

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy import select, delete
from app.modules.projects.relatedEntities.judges.models import ProjectJudge

async def remove_judges_for_project(project_id: int = 3):
    """Remove all judges for a specific project"""
    
    # Use the same database URL as the app (inside Docker, db service is on port 5432)
    DATABASE_URL = "postgresql+asyncpg://postgres:test1234@db:5432/hub"
    
    engine = create_async_engine(DATABASE_URL)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    try:
        async with async_session() as session:
            # First, let's see what judges exist for the project
            result = await session.execute(
                select(ProjectJudge).filter(ProjectJudge.projectId == project_id)
            )
            judges = result.scalars().all()
            print(f'Found {len(judges)} judges for project {project_id}:')
            for judge in judges:
                print(f'  Judge ID: {judge.id}, User ID: {judge.judgeUserId}, Active: {judge.isActive}')
            
            if judges:
                # Delete all judges for the project
                delete_result = await session.execute(
                    delete(ProjectJudge).where(ProjectJudge.projectId == project_id)
                )
                await session.commit()
                print(f'✅ Deleted {delete_result.rowcount} judge assignments for project {project_id}')
            else:
                print(f'No judges found for project {project_id}')
                
    except Exception as e:
        print(f'❌ Error: {e}')
    finally:
        await engine.dispose()

if __name__ == "__main__":
    asyncio.run(remove_judges_for_project())
