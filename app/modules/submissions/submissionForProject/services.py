from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import and_
from typing import Optional
from app.exceptions.models import CustomError
from .models import SubmissionForProject, SubmissionStatusEnum, SubmittedViaEnum
from app.modules.projects.models import Project

async def start_project(
    db: AsyncSession,
    user_id: int,
    project_id: int
) -> SubmissionForProject:
    """
    Start a project for a user by creating a SubmissionForProject record
    """
    # Check if project exists
    project_query = select(Project).where(Project.id == project_id)
    project_result = await db.execute(project_query)
    project = project_result.scalar_one_or_none()
    
    if not project:
        raise CustomError(status_code=404, message="Project not found")
    
    # Check if user is the creator (can't start own project)
    if project.createdByUserId == user_id:
        raise CustomError(status_code=400, message="You cannot start your own project")
    
    # Check if user has already started this project
    existing_query = select(SubmissionForProject).where(
        and_(
            SubmissionForProject.project == project_id,
            SubmissionForProject.user == user_id
        )
    )
    existing_result = await db.execute(existing_query)
    existing_submission = existing_result.scalar_one_or_none()
    
    if existing_submission:
        raise CustomError(status_code=400, message="You have already started this project")
    
    # Create new submission
    new_submission = SubmissionForProject(
        project=project_id,
        user=user_id,
        submittedVia=SubmittedViaEnum.user,
        submittedByUserId=user_id,
        status=SubmissionStatusEnum.started,
        lateSubmission=False
    )
    
    db.add(new_submission)
    await db.commit()
    await db.refresh(new_submission)
    
    return new_submission

async def get_user_project_submission(
    db: AsyncSession,
    user_id: int,
    project_id: int
) -> Optional[SubmissionForProject]:
    """
    Get user's submission for a specific project
    """
    query = select(SubmissionForProject).where(
        and_(
            SubmissionForProject.project == project_id,
            SubmissionForProject.user == user_id
        )
    )
    result = await db.execute(query)
    return result.scalar_one_or_none()

async def get_user_project_submissions(
    db: AsyncSession,
    user_id: int
) -> list[SubmissionForProject]:
    """
    Get all project submissions for a user
    """
    query = select(SubmissionForProject).where(SubmissionForProject.user == user_id)
    result = await db.execute(query)
    return result.scalars().all()

async def update_project_submission(
    db: AsyncSession,
    submission_id: int,
    comment: Optional[str] = None,
    status: Optional[SubmissionStatusEnum] = None,
    point: Optional[int] = None,
    late_submission: Optional[bool] = None
) -> SubmissionForProject:
    """
    Update a project submission (typically by judges/scorers)
    """
    query = select(SubmissionForProject).where(SubmissionForProject.id == submission_id)
    result = await db.execute(query)
    submission = result.scalar_one_or_none()
    
    if not submission:
        raise CustomError(status_code=404, message="Submission not found")
    
    # Update fields if provided
    if comment is not None:
        submission.comment = comment
    if status is not None:
        submission.status = status
    if point is not None:
        submission.point = point
    if late_submission is not None:
        submission.lateSubmission = late_submission
    
    await db.commit()
    await db.refresh(submission)
    
    return submission
