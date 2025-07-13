from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import and_
from typing import Optional
from fastapi import UploadFile
from app.exceptions.models import CustomError
from .models import SubmissionForSubmittal, SubmissionStatusEnum, SubmittedViaEnum
from app.modules.projects.relatedEntities.modules.relatedEntities.submittals.models import Submittal
from app.modules.submissions.submissionForModule.models import SubmissionForModule, SubmissionStatusEnum as ModuleSubmissionStatusEnum
from app.modules.submissions.submissionForProject.models import SubmissionForProject, SubmissionStatusEnum as ProjectSubmissionStatusEnum
from app.modules.files.services import upload_file

async def create_submittal_submission(
    db: AsyncSession,
    user_id: int,
    submittal_id: int,
    module_id: int,
    project_id: int,
    submission_text: Optional[str] = None,
    submission_link: Optional[str] = None,
    submission_file: Optional[UploadFile] = None
) -> SubmissionForSubmittal:
    """
    Create a submittal submission for a user
    """
    # Check if submittal exists and belongs to the module
    submittal_query = select(Submittal).where(
        and_(Submittal.id == submittal_id, Submittal.moduleId == module_id)
    )
    submittal_result = await db.execute(submittal_query)
    submittal = submittal_result.scalar_one_or_none()
    
    if not submittal:
        raise CustomError(status_code=404, message="Submittal not found or doesn't belong to this module")
    
    # Check if user has started the module
    module_submission_query = select(SubmissionForModule).where(
        and_(
            SubmissionForModule.module == module_id,
            SubmissionForModule.user == user_id
        )
    )
    module_submission_result = await db.execute(module_submission_query)
    module_submission = module_submission_result.scalar_one_or_none()
    
    if not module_submission:
        raise CustomError(status_code=400, message="You must start the module before submitting submittals")
    
    # Check if user has already submitted this submittal
    existing_query = select(SubmissionForSubmittal).where(
        and_(
            SubmissionForSubmittal.submittal == submittal_id,
            SubmissionForSubmittal.user == user_id
        )
    )
    existing_result = await db.execute(existing_query)
    existing_submission = existing_result.scalar_one_or_none()
    
    if existing_submission:
        raise CustomError(status_code=400, message="You have already submitted this submittal")
    
    # Validate submission based on submittal type
    if submittal.type.value == "text" and not submission_text:
        raise CustomError(status_code=400, message="Text submission is required for this submittal")
    elif submittal.type.value == "link" and not submission_link:
        raise CustomError(status_code=400, message="Link submission is required for this submittal")
    elif submittal.type.value == "file" and not submission_file:
        raise CustomError(status_code=400, message="File submission is required for this submittal")
    
    # Handle file upload if provided
    file_url = None
    if submission_file:
        uploaded_file = await upload_file(db, submission_file)
        file_url = uploaded_file["url"]
    
    # Create new submittal submission
    new_submission = SubmissionForSubmittal(
        submittal=submittal_id,
        module=module_id,
        project=project_id,
        user=user_id,
        submittedVia=SubmittedViaEnum.user,
        submittedByUserId=user_id,
        submissionText=submission_text,
        submissionLink=submission_link,
        submissionFile=file_url,
        status=SubmissionStatusEnum.pending,
        lateSubmission=False
    )
    
    db.add(new_submission)
    await db.commit()
    await db.refresh(new_submission)

    # TODO: Add completion status logic later
    # await _update_completion_status(db, user_id, module_id, project_id)

    return new_submission

async def update_submittal_submission(
    db: AsyncSession,
    user_id: int,
    submission_id: int,
    submission_text: Optional[str] = None,
    submission_link: Optional[str] = None,
    submission_file: Optional[UploadFile] = None
) -> SubmissionForSubmittal:
    """
    Update a submittal submission
    """
    query = select(SubmissionForSubmittal).where(
        and_(
            SubmissionForSubmittal.id == submission_id,
            SubmissionForSubmittal.user == user_id
        )
    )
    result = await db.execute(query)
    submission = result.scalar_one_or_none()
    
    if not submission:
        raise CustomError(status_code=404, message="Submission not found or you don't have permission to update it")
    
    # Handle file upload if provided
    if submission_file:
        uploaded_file = await upload_file(db, submission_file)
        submission.submissionFile = uploaded_file["url"]
    
    # Update other fields if provided
    if submission_text is not None:
        submission.submissionText = submission_text
    if submission_link is not None:
        submission.submissionLink = submission_link
    
    await db.commit()
    await db.refresh(submission)

    return submission


async def _update_completion_status(
    db: AsyncSession,
    user_id: int,
    module_id: int,
    project_id: int
):
    """
    Check and update module/project completion status after submittal submission
    """
    # Get all submittals for this module
    submittals_query = select(Submittal).where(Submittal.moduleId == module_id)
    submittals_result = await db.execute(submittals_query)
    all_submittals = submittals_result.scalars().all()

    if not all_submittals:
        return

    # Get all submittal submissions for this user and module
    submissions_query = select(SubmissionForSubmittal).where(
        and_(
            SubmissionForSubmittal.user == user_id,
            SubmissionForSubmittal.module == module_id,
            SubmissionForSubmittal.status == SubmissionStatusEnum.submitted
        )
    )
    submissions_result = await db.execute(submissions_query)
    user_submissions = submissions_result.scalars().all()

    # Check if all submittals are completed
    submitted_submittal_ids = {sub.submittal for sub in user_submissions}
    all_submittal_ids = {sub.id for sub in all_submittals}

    if submitted_submittal_ids >= all_submittal_ids:
        # All submittals completed, update module submission status
        module_submission_query = select(SubmissionForModule).where(
            and_(
                SubmissionForModule.user == user_id,
                SubmissionForModule.module == module_id
            )
        )
        module_submission_result = await db.execute(module_submission_query)
        module_submission = module_submission_result.scalar_one_or_none()

        if module_submission and module_submission.status != ModuleSubmissionStatusEnum.approved:
            module_submission.status = ModuleSubmissionStatusEnum.approved
            await db.commit()

            # Check if all modules in project are completed
            await _check_project_completion(db, user_id, project_id)


async def _check_project_completion(
    db: AsyncSession,
    user_id: int,
    project_id: int
):
    """
    Check if all modules in a project are completed and update project status
    """
    # Get all module submissions for this user and project
    module_submissions_query = select(SubmissionForModule).where(
        and_(
            SubmissionForModule.user == user_id,
            SubmissionForModule.project == project_id
        )
    )
    module_submissions_result = await db.execute(module_submissions_query)
    module_submissions = module_submissions_result.scalars().all()

    if not module_submissions:
        return

    # Check if all modules are approved (completed)
    all_completed = all(
        sub.status == ModuleSubmissionStatusEnum.approved
        for sub in module_submissions
    )

    if all_completed:
        # Update project submission status
        project_submission_query = select(SubmissionForProject).where(
            and_(
                SubmissionForProject.user == user_id,
                SubmissionForProject.project == project_id
            )
        )
        project_submission_result = await db.execute(project_submission_query)
        project_submission = project_submission_result.scalar_one_or_none()

        if project_submission and project_submission.status != ProjectSubmissionStatusEnum.approved:
            project_submission.status = ProjectSubmissionStatusEnum.approved
            await db.commit()

async def get_user_submittal_submission(
    db: AsyncSession,
    user_id: int,
    submittal_id: int
) -> Optional[SubmissionForSubmittal]:
    """
    Get user's submission for a specific submittal
    """
    query = select(SubmissionForSubmittal).where(
        and_(
            SubmissionForSubmittal.submittal == submittal_id,
            SubmissionForSubmittal.user == user_id
        )
    )
    result = await db.execute(query)
    return result.scalar_one_or_none()

async def get_user_submittal_submissions(
    db: AsyncSession,
    user_id: int,
    module_id: Optional[int] = None,
    project_id: Optional[int] = None
) -> list[SubmissionForSubmittal]:
    """
    Get all submittal submissions for a user, optionally filtered by module or project
    """
    query = select(SubmissionForSubmittal).where(SubmissionForSubmittal.user == user_id)
    
    if module_id:
        query = query.where(SubmissionForSubmittal.module == module_id)
    if project_id:
        query = query.where(SubmissionForSubmittal.project == project_id)
    
    result = await db.execute(query)
    return result.scalars().all()

async def grade_submittal_submission(
    db: AsyncSession,
    submission_id: int,
    comment: Optional[str] = None,
    status: Optional[SubmissionStatusEnum] = None,
    point: Optional[int] = None,
    late_submission: Optional[bool] = None
) -> SubmissionForSubmittal:
    """
    Grade a submittal submission (typically by judges/scorers)
    """
    query = select(SubmissionForSubmittal).where(SubmissionForSubmittal.id == submission_id)
    result = await db.execute(query)
    submission = result.scalar_one_or_none()
    
    if not submission:
        raise CustomError(status_code=404, message="Submittal submission not found")
    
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
