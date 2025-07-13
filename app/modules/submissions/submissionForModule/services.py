from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import and_
from typing import Optional
from app.exceptions.models import CustomError
from .models import SubmissionForModule, SubmissionStatusEnum, SubmittedViaEnum
from app.modules.projects.relatedEntities.modules.models import Module
from app.modules.submissions.submissionForProject.models import SubmissionForProject

async def start_module(
    db: AsyncSession,
    user_id: int,
    module_id: int,
    project_id: int
) -> SubmissionForModule:
    """
    Start a module for a user by creating a SubmissionForModule record
    """
    # Check if module exists and belongs to the project
    module_query = select(Module).where(
        and_(Module.id == module_id, Module.projectId == project_id)
    )
    module_result = await db.execute(module_query)
    module = module_result.scalar_one_or_none()
    
    if not module:
        raise CustomError(status_code=404, message="Module not found or doesn't belong to this project")
    
    # Check if user has started the project
    project_submission_query = select(SubmissionForProject).where(
        and_(
            SubmissionForProject.project == project_id,
            SubmissionForProject.user == user_id
        )
    )
    project_submission_result = await db.execute(project_submission_query)
    project_submission = project_submission_result.scalar_one_or_none()
    
    if not project_submission:
        raise CustomError(status_code=400, message="You must start the project before starting modules")
    
    # Check if user has already started this module
    existing_query = select(SubmissionForModule).where(
        and_(
            SubmissionForModule.module == module_id,
            SubmissionForModule.user == user_id
        )
    )
    existing_result = await db.execute(existing_query)
    existing_submission = existing_result.scalar_one_or_none()
    
    if existing_submission:
        raise CustomError(status_code=400, message="You have already started this module")
    
    # Create new module submission
    new_submission = SubmissionForModule(
        module=module_id,
        project=project_id,
        user=user_id,
        submittedVia=SubmittedViaEnum.user,
        submittedByUserId=user_id,
        status=SubmissionStatusEnum.started,
        startedByUserId=user_id,
        lateSubmission=False
    )
    
    db.add(new_submission)
    await db.commit()
    await db.refresh(new_submission)
    
    return new_submission

async def get_user_module_submission(
    db: AsyncSession,
    user_id: int,
    module_id: int
) -> Optional[SubmissionForModule]:
    """
    Get user's submission for a specific module
    """
    query = select(SubmissionForModule).where(
        and_(
            SubmissionForModule.module == module_id,
            SubmissionForModule.user == user_id
        )
    )
    result = await db.execute(query)
    return result.scalar_one_or_none()

async def get_user_module_submissions(
    db: AsyncSession,
    user_id: int,
    project_id: Optional[int] = None
) -> list[SubmissionForModule]:
    """
    Get all module submissions for a user, optionally filtered by project
    """
    query = select(SubmissionForModule).where(SubmissionForModule.user == user_id)
    
    if project_id:
        query = query.where(SubmissionForModule.project == project_id)
    
    result = await db.execute(query)
    return result.scalars().all()

async def complete_module(
    db: AsyncSession,
    user_id: int,
    module_id: int,
    project_id: int
) -> SubmissionForModule:
    """
    Complete a module for a user by changing status from 'started' to 'pending'
    """
    # Get user's module submission
    query = select(SubmissionForModule).where(
        and_(
            SubmissionForModule.module == module_id,
            SubmissionForModule.project == project_id,
            SubmissionForModule.user == user_id
        )
    )
    result = await db.execute(query)
    submission = result.scalar_one_or_none()

    if not submission:
        raise CustomError(status_code=404, message="Module submission not found. Please start the module first.")

    # Check if module is in 'started' status
    if submission.status != SubmissionStatusEnum.started:
        raise CustomError(status_code=400, message=f"Module cannot be completed. Current status: {submission.status}")

    # Update status to pending
    submission.status = SubmissionStatusEnum.pending

    await db.commit()
    await db.refresh(submission)

    return submission

async def update_module_submission(
    db: AsyncSession,
    submission_id: int,
    comment: Optional[str] = None,
    status: Optional[SubmissionStatusEnum] = None,
    point: Optional[int] = None,
    late_submission: Optional[bool] = None
) -> SubmissionForModule:
    """
    Update a module submission (typically by judges/scorers)
    """
    query = select(SubmissionForModule).where(SubmissionForModule.id == submission_id)
    result = await db.execute(query)
    submission = result.scalar_one_or_none()

    if not submission:
        raise CustomError(status_code=404, message="Module submission not found")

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
