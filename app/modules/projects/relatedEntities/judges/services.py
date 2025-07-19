from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import and_, select, func
from typing import List, Dict, Optional
from datetime import datetime, timezone
from app.exceptions.models import CustomError
from .models import ProjectJudge, SubmissionScore, ModuleScoringSession, ScoreStatusEnum
from .schemas import (
    ProjectJudgeCreateRequest,
    ProjectJudgeUpdateRequest,
    ProjectJudgeInvitationAcceptRequest,
    SubmissionScoreRequest,
    BulkScoreRequest,
    ReviewModeRequest,
    FinalizeScoresRequest
)
from app.modules.users.models import User
from app.modules.projects.models import Project

# Helper functions for async database operations
async def get_user_by_id(db: AsyncSession, user_id: int) -> User:
    """Get user by ID asynchronously"""
    result = await db.execute(select(User).filter(User.id == user_id))
    return result.scalar_one_or_none()

async def get_project_by_id(db: AsyncSession, project_id: int) -> Project:
    """Get project by ID asynchronously"""
    result = await db.execute(select(Project).filter(Project.id == project_id))
    return result.scalar_one_or_none()

async def create_project_judge( db: AsyncSession, body: ProjectJudgeCreateRequest, assigned_by_user_id: int) -> dict:
    """
    Create a new project judge assignment
    Only project creators and system admins can assign judges
    """
    # Verify the project exists and user has permission
    project = await get_project_by_id(db, body.projectId)
    if not project:
        raise CustomError(status_code=422, message="Project not found")

    # Check if user is project creator or admin
    assigned_by_user = await get_user_by_id(db, assigned_by_user_id)
    if not assigned_by_user:
        raise CustomError(status_code=422, message="Assigned by user not found")
    
    if project.createdByUserId != assigned_by_user_id and assigned_by_user.role != "admin":
        raise CustomError(status_code=403, message="Only project creators and admins can assign judges")
    
    
    # Verify the judge user exists
    judge_user = await get_user_by_id(db, body.judgeUserId)
    if not judge_user:
        raise CustomError(status_code=422, message="Judge user not found")
    
    # Check if judge is already assigned to this project (prevent duplicates)
    existing_judge_result = await db.execute(select(ProjectJudge).filter(
        and_(
            ProjectJudge.projectId == body.projectId,
            ProjectJudge.judgeUserId == body.judgeUserId,
            ProjectJudge.isActive == True
        )
    ))
    existing_judge = existing_judge_result.scalar_one_or_none()

    if existing_judge:
        raise CustomError(status_code=422, message="This user is already assigned")
    
    # Create the project judge assignment
    project_judge = ProjectJudge(
        projectId=body.projectId,
        judgeUserId=body.judgeUserId,
        assignedByUserId=assigned_by_user_id,
        canScoreModules=body.canScoreModules,
        canViewAllSubmissions=body.canViewAllSubmissions,
        invitationMessage=body.invitationMessage,
        isActive=True,
        invitationAccepted=False
    )
    
    db.add(project_judge)
    await db.commit()
    await db.refresh(project_judge)
    
    # Convert ORM object to dict for response
    return {
        "id": project_judge.id,
        "projectId": project_judge.projectId,
        "judgeUserId": project_judge.judgeUserId,
        "assignedByUserId": project_judge.assignedByUserId,
        "isActive": project_judge.isActive,
        "canScoreModules": project_judge.canScoreModules,
        "canViewAllSubmissions": project_judge.canViewAllSubmissions,
        "invitationMessage": project_judge.invitationMessage,
        "invitationAccepted": project_judge.invitationAccepted,
        "createdAt": project_judge.createdAt
    }

async def get_project_judges(db: AsyncSession, project_id: int, user_id: int) -> List[dict]:
    """
    Get all judges for a project
    Only project creators, assigned judges, and admins can view
    """
    # Verify the project exists and user has permission
    project = await get_project_by_id(db, project_id)
    if not project:
        raise CustomError(status_code=422, message="Project not found")
    
    user =await get_user_by_id(db, user_id)
    if not user:
        raise CustomError(status_code=422, message="User not found")
    
    # Check permissions
    is_project_creator = project.createdByUserId == user_id
    is_admin = user.role == "admin"
    judge_result = await db.execute(select(ProjectJudge).filter(
        and_(
            ProjectJudge.projectId == project_id,
            ProjectJudge.judgeUserId == user_id,
            ProjectJudge.isActive == True
        )
    ))
    is_assigned_judge = judge_result.scalar_one_or_none() is not None
    
    if not (is_project_creator or is_admin or is_assigned_judge):
        raise CustomError(status_code=403, message="Access denied")
    
    # Get all active judges for the project
    judges_result = await db.execute(select(ProjectJudge).filter(
        and_(
            ProjectJudge.projectId == project_id,
            ProjectJudge.isActive == True
        )
    ))
    judges = judges_result.scalars().all()
    
    # Build response with user details
    result = []
    for judge in judges:
        judge_user = await get_user_by_id(db, judge.judgeUserId)
        assigned_by_user = await get_user_by_id(db, judge.assignedByUserId)

        result.append({
            "id": judge.id,
            "projectId": judge.projectId,
            "judgeUserId": judge.judgeUserId,
            "judgeName": judge_user.name if judge_user else "Unknown",
            "judgeUserName": judge_user.userName if judge_user else "unknown",
            "judgePhotoUrl": judge_user.photoUrl if judge_user else None,
            "assignedByUserId": judge.assignedByUserId,
            "assignedByName": assigned_by_user.name if assigned_by_user else "Unknown",
            "isActive": judge.isActive,
            "canScoreModules": judge.canScoreModules,
            "canViewAllSubmissions": judge.canViewAllSubmissions,
            "invitationAccepted": judge.invitationAccepted,
            "createdAt": judge.createdAt
        })

    return result

async def update_project_judge(db: AsyncSession, judge_id: int, request: ProjectJudgeUpdateRequest, user_id: int) -> dict:
    """
    Update a project judge assignment
    Only project creators and admins can update
    """
    # Get the judge assignment
    result = await db.execute(select(ProjectJudge).filter(ProjectJudge.id == judge_id))
    project_judge = result.scalar_one_or_none()
    if not project_judge:
        raise CustomError(status_code=422, message="Judge assignment not found")

    # Verify permissions
    project = await get_project_by_id(db, project_judge.projectId)
    user = await get_user_by_id(db, user_id)

    if not (project.createdByUserId == user_id or user.role == "admin"):
        raise CustomError(status_code=403, message="Only project creators and admins can update judge assignments")

    # Update fields
    if request.isActive is not None:
        project_judge.isActive = request.isActive
    if request.canScoreModules is not None:
        project_judge.canScoreModules = request.canScoreModules
    if request.canViewAllSubmissions is not None:
        project_judge.canViewAllSubmissions = request.canViewAllSubmissions
    if request.invitationMessage is not None:
        project_judge.invitationMessage = request.invitationMessage

    await db.commit()
    await db.refresh(project_judge)

    # Convert ORM object to dict for response
    return {
        "id": project_judge.id,
        "projectId": project_judge.projectId,
        "judgeUserId": project_judge.judgeUserId,
        "assignedByUserId": project_judge.assignedByUserId,
        "isActive": project_judge.isActive,
        "canScoreModules": project_judge.canScoreModules,
        "canViewAllSubmissions": project_judge.canViewAllSubmissions,
        "invitationMessage": project_judge.invitationMessage,
        "invitationAccepted": project_judge.invitationAccepted,
        "createdAt": project_judge.createdAt,
        "updatedAt": project_judge.updatedAt
    }

async def accept_judge_invitation(db: AsyncSession, request: ProjectJudgeInvitationAcceptRequest, user_id: int) -> dict:
    """
    Accept or decline a judge invitation
    Only the invited judge can accept/decline
    """
    # Get the judge assignment
    result = await db.execute(select(ProjectJudge).filter(
        and_(
            ProjectJudge.projectId == request.projectId,
            ProjectJudge.judgeUserId == user_id,
            ProjectJudge.isActive == True
        )
    ))
    project_judge = result.scalar_one_or_none()

    if not project_judge:
        raise CustomError(status_code=422, message="Judge invitation not found")

    # Update invitation status
    project_judge.invitationAccepted = request.accept
    if request.accept:
        project_judge.invitationAcceptedAt = datetime.now(timezone.utc)
    else:
        project_judge.invitationAcceptedAt = None
        # Set isActive=False when declined - this hides the project from judge panel
        # but keeps the record for audit purposes
        project_judge.isActive = False

    await db.commit()
    await db.refresh(project_judge)

    # Convert ORM object to dict for response
    return {
        "id": project_judge.id,
        "projectId": project_judge.projectId,
        "judgeUserId": project_judge.judgeUserId,
        "assignedByUserId": project_judge.assignedByUserId,
        "isActive": project_judge.isActive,
        "canScoreModules": project_judge.canScoreModules,
        "canViewAllSubmissions": project_judge.canViewAllSubmissions,
        "invitationMessage": project_judge.invitationMessage,
        "invitationAccepted": project_judge.invitationAccepted,
        "invitationAcceptedAt": project_judge.invitationAcceptedAt,
        "createdAt": project_judge.createdAt
    }

async def get_user_judge_assignments(db: AsyncSession, user_id: int) -> List[dict]:
    """
    Get all judge assignments for a user
    """
    result = await db.execute(select(ProjectJudge).filter(
        and_(
            ProjectJudge.judgeUserId == user_id,
            ProjectJudge.isActive == True
        )
    ))
    judges = result.scalars().all()

    result = []
    for judge in judges:
        assigned_by_user = await get_user_by_id(db, judge.assignedByUserId)
        judge_user = await get_user_by_id(db, judge.judgeUserId)

        result.append({
            "id": judge.id,
            "projectId": judge.projectId,
            "judgeUserId": judge.judgeUserId,
            "judgeName": judge_user.name if judge_user else "Unknown",
            "judgeUserName": judge_user.userName if judge_user else "unknown",
            "judgePhotoUrl": judge_user.photoUrl if judge_user else None,
            "assignedByUserId": judge.assignedByUserId,
            "assignedByName": assigned_by_user.name if assigned_by_user else "Unknown",
            "isActive": judge.isActive,
            "canScoreModules": judge.canScoreModules,
            "canViewAllSubmissions": judge.canViewAllSubmissions,
            "invitationAccepted": judge.invitationAccepted,
            "createdAt": judge.createdAt
        })

    return result

async def remove_project_judge(db: AsyncSession, judge_id: int, user_id: int) -> bool:
    """
    Remove a judge from a project (hard delete)
    Only project creators and admins can remove judges

    Note: This is different from isActive=False which is used when judges decline invitations
    to hide projects from their judge panel while keeping the assignment record.
    """
    # Get the judge assignment
    result = await db.execute(select(ProjectJudge).filter(ProjectJudge.id == judge_id))
    project_judge = result.scalar_one_or_none()
    if not project_judge:
        raise CustomError(status_code=422, message="Judge assignment not found")

    # Verify permissions
    project = await get_project_by_id(db, project_judge.projectId)
    user = await get_user_by_id(db, user_id)

    if not (project.createdByUserId == user_id or user.role == "admin"):
        raise CustomError(status_code=403, message="Only project creators and admins can remove judge assignments")

    # Hard delete - completely remove the judge assignment from database
    await db.delete(project_judge)
    await db.commit()

    return True

async def get_judge_panel_projects(db: AsyncSession, user_id: int) -> List[dict]:
    """
    Get all projects where the user is assigned as a judge
    Returns detailed project information for the judge panel
    """
    result = await db.execute(select(ProjectJudge).filter(
        and_(
            ProjectJudge.judgeUserId == user_id,
            ProjectJudge.isActive == True
        )
    ))
    judges = result.scalars().all()

    result = []
    for judge in judges:
        project = await get_project_by_id(db, judge.projectId)
        creator = await get_user_by_id(db, project.createdByUserId) if project else None

        if project:
            result.append({
                "id": judge.id,
                "projectId": judge.projectId,
                "projectTitle": project.title,
                "projectDescription": project.description,
                "projectCreatorName": creator.name if creator else "Unknown",
                "canScoreModules": judge.canScoreModules,
                "canViewAllSubmissions": judge.canViewAllSubmissions,
                "invitationAccepted": judge.invitationAccepted,
                "invitationMessage": judge.invitationMessage,
                "assignedAt": judge.createdAt
            })

    return result

async def get_judge_invitation_summary(db: AsyncSession, user_id: int) -> dict:
    """
    Get summary of judge invitations for a user
    """
    result = await db.execute(select(ProjectJudge).filter(
        and_(
            ProjectJudge.judgeUserId == user_id,
            ProjectJudge.isActive == True
        )
    ))
    judges = result.scalars().all()

    total = len(judges)
    accepted = len([j for j in judges if j.invitationAccepted])
    pending = len([j for j in judges if not j.invitationAccepted])
    declined = 0  # Declined invitations are set to isActive=False

    return {
        "totalInvitations": total,
        "pendingInvitations": pending,
        "acceptedInvitations": accepted,
        "declinedInvitations": declined
    }


# ============================================================================
# SCORING SYSTEM SERVICES
# ============================================================================

async def get_judge_projects_for_scoring(db: AsyncSession, user_id: int) -> List[dict]:
    """
    Get all projects where the user is an active judge
    Returns projects with scoring progress information
    """
    result = await db.execute(select(ProjectJudge).filter(
        and_(
            ProjectJudge.judgeUserId == user_id,
            ProjectJudge.isActive == True,
            ProjectJudge.invitationAccepted == True,
            ProjectJudge.canScoreModules == True
        )
    ))
    judge_assignments = result.scalars().all()

    projects = []
    for assignment in judge_assignments:
        project = await get_project_by_id(db, assignment.projectId)
        if project:
            # Get modules count and scoring progress
            modules_result = await db.execute(
                select(func.count()).select_from(
                    db.query("modules").filter("modules.projectId == assignment.projectId")
                )
            )
            total_modules = modules_result.scalar() or 0

            # Get completed scoring sessions
            completed_sessions = await db.execute(
                select(func.count()).select_from(ModuleScoringSession).filter(
                    and_(
                        ModuleScoringSession.judgeId == user_id,
                        ModuleScoringSession.status == ScoreStatusEnum.COMPLETED
                    )
                )
            )
            completed_count = completed_sessions.scalar() or 0

            projects.append({
                "id": project.id,
                "title": project.title,
                "description": project.description,
                "totalModules": total_modules,
                "completedModules": completed_count,
                "pendingModules": total_modules - completed_count,
                "assignmentId": assignment.id,
                "canScoreModules": assignment.canScoreModules,
                "canViewAllSubmissions": assignment.canViewAllSubmissions
            })

    return projects


async def get_judge_project_details(db: AsyncSession, project_id: int, user_id: int) -> dict:
    """
    Get project details for a judge
    """
    # Verify judge has access to this project
    judge_assignment = await db.execute(select(ProjectJudge).filter(
        and_(
            ProjectJudge.projectId == project_id,
            ProjectJudge.judgeUserId == user_id,
            ProjectJudge.isActive == True
        )
    ))
    assignment = judge_assignment.scalar_one_or_none()
    if not assignment:
        raise CustomError(status_code=403, message="You don't have permission to view this project")

    # Get project details
    project = await get_project_by_id(db, project_id)
    if not project:
        raise CustomError(status_code=404, message="Project not found")

    # Get creator details
    creator = await get_user_by_id(db, project.createdByUserId)

    # Get module count
    from app.modules.projects.relatedEntities.modules.models import Module
    module_count_result = await db.execute(select(func.count()).select_from(Module).filter(
        Module.projectId == project_id
    ))
    total_modules = module_count_result.scalar() or 0

    # Get completed modules count (this would need to be defined based on your business logic)
    # For now, we'll set it to 0
    completed_modules = 0

    return {
        "id": project.id,
        "title": project.title,
        "description": project.description,
        "creatorName": creator.name if creator else "Unknown",
        "totalModules": total_modules,
        "completedModules": completed_modules,
        "canScore": assignment.canScoreModules,
        "canViewAll": assignment.canViewAllSubmissions
    }


async def get_project_modules_for_scoring(db: AsyncSession, project_id: int, user_id: int) -> List[dict]:
    """
    Get all modules for a project with scoring progress for the judge
    """
    # Verify judge has access to this project
    judge_assignment = await db.execute(select(ProjectJudge).filter(
        and_(
            ProjectJudge.projectId == project_id,
            ProjectJudge.judgeUserId == user_id,
            ProjectJudge.isActive == True,
            ProjectJudge.canScoreModules == True
        )
    ))
    assignment = judge_assignment.scalar_one_or_none()
    if not assignment:
        raise CustomError(status_code=403, message="You don't have permission to score this project")

    # Get project modules
    from app.modules.projects.relatedEntities.modules.models import Module
    modules_result = await db.execute(select(Module).filter(
        Module.projectId == project_id
    ).order_by(Module.module_no))

    modules_data = modules_result.scalars().all()

    # Get submission statistics for each module
    from app.modules.submissions.submissionForModule.models import SubmissionForModule
    from app.modules.submissions.submissionForModule.schemas import SubmissionStatusEnum

    modules = []
    for module in modules_data:
        # Total submissions
        total_result = await db.execute(select(func.count()).select_from(SubmissionForModule).filter(
            SubmissionForModule.module == module.id
        ))
        total = total_result.scalar() or 0

        # Started submissions
        started_result = await db.execute(select(func.count()).select_from(SubmissionForModule).filter(
            and_(
                SubmissionForModule.module == module.id,
                SubmissionForModule.status == SubmissionStatusEnum.started
            )
        ))
        started = started_result.scalar() or 0

        # Pending submissions
        pending_result = await db.execute(select(func.count()).select_from(SubmissionForModule).filter(
            and_(
                SubmissionForModule.module == module.id,
                SubmissionForModule.status == SubmissionStatusEnum.pending
            )
        ))
        pending = pending_result.scalar() or 0

        # Approved submissions
        approved_result = await db.execute(select(func.count()).select_from(SubmissionForModule).filter(
            and_(
                SubmissionForModule.module == module.id,
                SubmissionForModule.status == SubmissionStatusEnum.approved
            )
        ))
        approved = approved_result.scalar() or 0

        # Rejected submissions
        rejected_result = await db.execute(select(func.count()).select_from(SubmissionForModule).filter(
            and_(
                SubmissionForModule.module == module.id,
                SubmissionForModule.status == SubmissionStatusEnum.rejected
            )
        ))
        rejected = rejected_result.scalar() or 0

        modules.append({
            "id": module.id,
            "title": module.title,
            "description": module.description,
            "points": module.points,
            "moduleNo": module.module_no,
            "category": module.category.value,
            "publishedOn": module.published_on,
            "expiredOn": module.expired_on,
            "submissionStats": {
                "total": total,
                "started": started,
                "pending": pending,
                "approved": approved,
                "rejected": rejected
            },
            "canScore": assignment.canScoreModules,
            "canViewAll": assignment.canViewAllSubmissions
        })

    return modules


async def get_module_submissions_for_scoring(db: AsyncSession, module_id: int, user_id: int) -> dict:
    """
    Get all submissions for a module that need to be scored by the judge
    Returns submissions grouped by submittal
    """
    # Verify judge has access to score this module
    # This would need to check if the module belongs to a project the judge is assigned to

    # Get or create scoring session
    session_result = await db.execute(select(ModuleScoringSession).filter(
        and_(
            ModuleScoringSession.moduleId == module_id,
            ModuleScoringSession.judgeId == user_id
        )
    ))
    scoring_session = session_result.scalar_one_or_none()

    if not scoring_session:
        # Create new scoring session
        scoring_session = ModuleScoringSession(
            moduleId=module_id,
            judgeId=user_id,
            projectJudgeId=1,  # TODO: Get actual project judge ID
            status=ScoreStatusEnum.PENDING,
            totalSubmissions=0,
            scoredSubmissions=0
        )
        db.add(scoring_session)
        await db.commit()
        await db.refresh(scoring_session)

    # TODO: Get actual submissions when submission models are available
    submissions_by_submittal = []

    return {
        "moduleId": module_id,
        "scoringSession": {
            "id": scoring_session.id,
            "status": scoring_session.status.value,
            "totalSubmissions": scoring_session.totalSubmissions,
            "scoredSubmissions": scoring_session.scoredSubmissions,
            "isInReviewMode": scoring_session.isInReviewMode,
            "reviewStartedAt": scoring_session.reviewStartedAt,
            "createdAt": scoring_session.createdAt,
            "updatedAt": scoring_session.updatedAt,
            "completedAt": scoring_session.completedAt
        },
        "submissionsBySubmittal": submissions_by_submittal
    }


async def submit_submission_score(db: AsyncSession, score_request: SubmissionScoreRequest, user_id: int) -> dict:
    """
    Submit or update a score for a specific submission
    """
    # Check if score already exists
    existing_score_result = await db.execute(select(SubmissionScore).filter(
        and_(
            SubmissionScore.submissionForSubmittalId == score_request.submissionForSubmittalId,
            SubmissionScore.judgeId == user_id
        )
    ))
    existing_score = existing_score_result.scalar_one_or_none()

    if existing_score:
        # Update existing score
        existing_score.score = score_request.score
        existing_score.maxScore = score_request.maxScore
        existing_score.comments = score_request.comments
        existing_score.updatedAt = datetime.now(timezone.utc)

        await db.commit()
        await db.refresh(existing_score)

        return {
            "id": existing_score.id,
            "submissionForSubmittalId": existing_score.submissionForSubmittalId,
            "score": existing_score.score,
            "maxScore": existing_score.maxScore,
            "comments": existing_score.comments,
            "status": existing_score.status.value,
            "updatedAt": existing_score.updatedAt
        }
    else:
        # Create new score
        new_score = SubmissionScore(
            submissionForSubmittalId=score_request.submissionForSubmittalId,
            judgeId=user_id,
            projectJudgeId=1,  # TODO: Get actual project judge ID
            score=score_request.score,
            maxScore=score_request.maxScore,
            comments=score_request.comments,
            status=ScoreStatusEnum.PENDING
        )

        db.add(new_score)
        await db.commit()
        await db.refresh(new_score)

        return {
            "id": new_score.id,
            "submissionForSubmittalId": new_score.submissionForSubmittalId,
            "score": new_score.score,
            "maxScore": new_score.maxScore,
            "comments": new_score.comments,
            "status": new_score.status.value,
            "createdAt": new_score.createdAt
        }


async def submit_bulk_scores(db: AsyncSession, bulk_request: BulkScoreRequest, user_id: int) -> dict:
    """
    Submit multiple scores at once and optionally move to review mode
    """
    results = []

    for score_request in bulk_request.scores:
        try:
            result = await submit_submission_score(db, score_request, user_id)
            results.append(result)
        except Exception as e:
            results.append({
                "submissionForSubmittalId": score_request.submissionForSubmittalId,
                "error": str(e)
            })

    # Update scoring session if moving to review
    if bulk_request.moveToReview:
        session_result = await db.execute(select(ModuleScoringSession).filter(
            and_(
                ModuleScoringSession.moduleId == bulk_request.moduleId,
                ModuleScoringSession.judgeId == user_id
            )
        ))
        session = session_result.scalar_one_or_none()

        if session:
            session.isInReviewMode = True
            session.reviewStartedAt = datetime.now(timezone.utc)
            session.status = ScoreStatusEnum.IN_REVIEW
            await db.commit()

    return {
        "moduleId": bulk_request.moduleId,
        "processedScores": len(results),
        "results": results,
        "movedToReview": bulk_request.moveToReview
    }


async def toggle_review_mode(db: AsyncSession, review_request: ReviewModeRequest, user_id: int) -> dict:
    """
    Enter or exit review mode for a module
    """
    session_result = await db.execute(select(ModuleScoringSession).filter(
        and_(
            ModuleScoringSession.moduleId == review_request.moduleId,
            ModuleScoringSession.judgeId == user_id
        )
    ))
    session = session_result.scalar_one_or_none()

    if not session:
        raise CustomError(status_code=404, message="Scoring session not found")

    if review_request.enterReview:
        session.isInReviewMode = True
        session.reviewStartedAt = datetime.now(timezone.utc)
        session.status = ScoreStatusEnum.IN_REVIEW
    else:
        session.isInReviewMode = False
        session.reviewStartedAt = None
        session.status = ScoreStatusEnum.PENDING

    await db.commit()
    await db.refresh(session)

    return {
        "moduleId": review_request.moduleId,
        "isInReviewMode": session.isInReviewMode,
        "status": session.status.value,
        "reviewStartedAt": session.reviewStartedAt
    }


async def finalize_module_scores(db: AsyncSession, finalize_request: FinalizeScoresRequest, user_id: int) -> dict:
    """
    Finalize all scores for a module (complete the scoring process)
    """
    session_result = await db.execute(select(ModuleScoringSession).filter(
        and_(
            ModuleScoringSession.moduleId == finalize_request.moduleId,
            ModuleScoringSession.judgeId == user_id
        )
    ))
    session = session_result.scalar_one_or_none()

    if not session:
        raise CustomError(status_code=404, message="Scoring session not found")

    if not session.isInReviewMode:
        raise CustomError(status_code=400, message="Must be in review mode to finalize scores")

    # Update all scores to completed status
    await db.execute(
        SubmissionScore.__table__.update()
        .where(SubmissionScore.judgeId == user_id)
        .values(
            status=ScoreStatusEnum.COMPLETED,
            completedAt=datetime.now(timezone.utc)
        )
    )

    # Update session
    session.status = ScoreStatusEnum.COMPLETED
    session.completedAt = datetime.now(timezone.utc)
    session.isInReviewMode = False

    await db.commit()

    return {
        "moduleId": finalize_request.moduleId,
        "status": "completed",
        "completedAt": session.completedAt,
        "message": "All scores have been finalized successfully"
    }


# ============================================================================
# JUDGE MODULE OVERVIEW SERVICES
# ============================================================================

async def get_judge_module_overview(db: AsyncSession, project_id: int, module_id: int, user_id: int) -> dict:
    """
    Get module overview with submission statistics for a judge
    """
    # Verify judge has access to this project
    judge_assignment = await db.execute(select(ProjectJudge).filter(
        and_(
            ProjectJudge.projectId == project_id,
            ProjectJudge.judgeUserId == user_id,
            ProjectJudge.isActive == True
        )
    ))
    assignment = judge_assignment.scalar_one_or_none()
    if not assignment:
        raise CustomError(status_code=403, message="You don't have permission to view this project")

    # Get module details
    from app.modules.projects.relatedEntities.modules.models import Module
    module_result = await db.execute(select(Module).filter(
        and_(
            Module.id == module_id,
            Module.projectId == project_id
        )
    ))
    module = module_result.scalar_one_or_none()
    if not module:
        raise CustomError(status_code=404, message="Module not found")

    # Get submission statistics
    from app.modules.submissions.submissionForModule.models import SubmissionForModule
    from app.modules.submissions.submissionForModule.schemas import SubmissionStatusEnum

    # Total submissions
    total_result = await db.execute(select(func.count()).select_from(SubmissionForModule).filter(
        SubmissionForModule.module == module_id
    ))
    total = total_result.scalar() or 0

    # Started submissions
    started_result = await db.execute(select(func.count()).select_from(SubmissionForModule).filter(
        and_(
            SubmissionForModule.module == module_id,
            SubmissionForModule.status == SubmissionStatusEnum.started
        )
    ))
    started = started_result.scalar() or 0

    # Pending submissions
    pending_result = await db.execute(select(func.count()).select_from(SubmissionForModule).filter(
        and_(
            SubmissionForModule.module == module_id,
            SubmissionForModule.status == SubmissionStatusEnum.pending
        )
    ))
    pending = pending_result.scalar() or 0

    # Approved submissions
    approved_result = await db.execute(select(func.count()).select_from(SubmissionForModule).filter(
        and_(
            SubmissionForModule.module == module_id,
            SubmissionForModule.status == SubmissionStatusEnum.approved
        )
    ))
    approved = approved_result.scalar() or 0

    # Rejected submissions
    rejected_result = await db.execute(select(func.count()).select_from(SubmissionForModule).filter(
        and_(
            SubmissionForModule.module == module_id,
            SubmissionForModule.status == SubmissionStatusEnum.rejected
        )
    ))
    rejected = rejected_result.scalar() or 0

    return {
        "id": module.id,
        "title": module.title,
        "description": module.description,
        "points": module.points,
        "moduleNo": module.module_no,
        "category": module.category.value,
        "publishedOn": module.published_on,
        "expiredOn": module.expired_on,
        "submissionStats": {
            "total": total,
            "started": started,
            "pending": pending,
            "approved": approved,
            "rejected": rejected
        },
        "canScore": assignment.canScoreModules,
        "canViewAll": assignment.canViewAllSubmissions
    }


async def get_module_submissions_list(
    db: AsyncSession,
    project_id: int,
    module_id: int,
    user_id: int,
    status_filter: Optional[str] = None,
    sort_by: str = "updatedAt",
    sort_order: str = "desc"
) -> List[dict]:
    """
    Get all SubmissionForModule for a specific module with filtering and sorting
    """
    # Verify judge has access to this project
    judge_assignment = await db.execute(select(ProjectJudge).filter(
        and_(
            ProjectJudge.projectId == project_id,
            ProjectJudge.judgeUserId == user_id,
            ProjectJudge.isActive == True
        )
    ))
    assignment = judge_assignment.scalar_one_or_none()
    if not assignment:
        raise CustomError(status_code=403, message="You don't have permission to view this project")

    # Build query for submissions
    from app.modules.submissions.submissionForModule.models import SubmissionForModule
    from app.modules.submissions.submissionForModule.schemas import SubmissionStatusEnum
    from app.modules.users.models import User

    query = select(SubmissionForModule, User).join(
        User, SubmissionForModule.user == User.id
    ).filter(SubmissionForModule.module == module_id)

    # Apply status filter if provided
    if status_filter and status_filter in ["started", "pending", "approved", "rejected"]:
        query = query.filter(SubmissionForModule.status == SubmissionStatusEnum(status_filter))

    # Apply sorting
    if sort_by == "createdAt":
        sort_column = SubmissionForModule.createdAt
    elif sort_by == "updatedAt":
        sort_column = SubmissionForModule.updatedAt
    else:
        sort_column = SubmissionForModule.updatedAt

    if sort_order == "asc":
        query = query.order_by(sort_column.asc())
    else:
        query = query.order_by(sort_column.desc())

    result = await db.execute(query)
    submissions_with_users = result.all()

    submissions_list = []
    for submission, user in submissions_with_users:
        submissions_list.append({
            "id": submission.id,
            "moduleId": submission.module,
            "userId": submission.user,
            "userName": user.userName,
            # "userEmail": user.email,
            "status": submission.status.value,
            "point": submission.point,
            "createdAt": submission.createdAt,
            "updatedAt": submission.updatedAt,
            "submittedAt": submission.updatedAt
        })

    return submissions_list


async def get_submission_details(
    db: AsyncSession,
    project_id: int,
    module_id: int,
    submission_id: int,
    user_id: int
) -> dict:
    """
    Get a specific SubmissionForModule with all related SubmissionForSubmittal records for scoring
    """
    # Verify judge has access to this project
    judge_assignment = await db.execute(select(ProjectJudge).filter(
        and_(
            ProjectJudge.projectId == project_id,
            ProjectJudge.judgeUserId == user_id,
            ProjectJudge.isActive == True
        )
    ))
    assignment = judge_assignment.scalar_one_or_none()
    if not assignment:
        raise CustomError(status_code=403, message="You don't have permission to view this project")

    # Get module details
    from app.modules.projects.relatedEntities.modules.models import Module
    module_result = await db.execute(select(Module).filter(
        and_(
            Module.id == module_id,
            Module.projectId == project_id
        )
    ))
    module = module_result.scalar_one_or_none()
    if not module:
        raise CustomError(status_code=404, message="Module not found")

    # Get submission details
    from app.modules.submissions.submissionForModule.models import SubmissionForModule
    from app.modules.users.models import User

    submission_query = select(SubmissionForModule, User).join(
        User, SubmissionForModule.user == User.id
    ).filter(
        and_(
            SubmissionForModule.id == submission_id,
            SubmissionForModule.module == module_id
        )
    )

    submission_result = await db.execute(submission_query)
    submission_data = submission_result.first()

    if not submission_data:
        raise CustomError(status_code=404, message="Submission not found")

    submission, user = submission_data

    # Get all submittals for this module
    from app.modules.projects.relatedEntities.modules.relatedEntities.submittals.models import Submittal
    submittals_query = select(Submittal).filter(Submittal.moduleId == module_id)
    submittals_result = await db.execute(submittals_query)
    submittals = submittals_result.scalars().all()

    # Get all submission for submittals
    from app.modules.submissions.submissionForSubmittal.models import SubmissionForSubmittal

    submittal_submissions = []
    for submittal in submittals:
        # Get the submission for this submittal
        submission_for_submittal_query = select(SubmissionForSubmittal).filter(
            and_(
                SubmissionForSubmittal.submittal == submittal.id,
                SubmissionForSubmittal.module == module_id,
                SubmissionForSubmittal.user == submission.user
            )
        )
        submission_for_submittal_result = await db.execute(submission_for_submittal_query)
        submission_for_submittal = submission_for_submittal_result.scalar_one_or_none()

        # Get score for this submission if it exists
        score = None
        if submission_for_submittal:
            score_query = select(SubmissionScore).filter(
                and_(
                    SubmissionScore.submissionForSubmittalId == submission_for_submittal.id,
                    SubmissionScore.judgeId == user_id
                )
            )
            score_result = await db.execute(score_query)
            score = score_result.scalar_one_or_none()

        submittal_data = {
            "submittal": {
                "id": submittal.id,
                "title": submittal.title,
                "type": submittal.type.value if hasattr(submittal.type, 'value') else str(submittal.type),
                "requirementNo": submittal.requirement_no
            },
            "submission": None,
            "score": None
        }

        if submission_for_submittal:
            submittal_data["submission"] = {
                "id": submission_for_submittal.id,
                "submittalId": submission_for_submittal.submittal,
                "content": submission_for_submittal.submissionText or submission_for_submittal.submissionLink,
                "file": submission_for_submittal.submissionFile,
                "comment": submission_for_submittal.comment,
                "status": submission_for_submittal.status.value if hasattr(submission_for_submittal.status, 'value') else str(submission_for_submittal.status),
                "createdAt": submission_for_submittal.createdAt,
                "updatedAt": submission_for_submittal.updatedAt
            }

        if score:
            submittal_data["score"] = {
                "id": score.id,
                "score": score.score,
                "maxScore": score.maxScore,
                "comments": score.comments,
                "status": score.status.value if hasattr(score.status, 'value') else str(score.status),
                "isReviewed": score.isReviewed,
                "createdAt": score.createdAt,
                "updatedAt": score.updatedAt
            }

        submittal_submissions.append(submittal_data)

    # Check if there's a scoring session for this module
    scoring_session_query = select(ModuleScoringSession).filter(
        and_(
            ModuleScoringSession.moduleId == module_id,
            ModuleScoringSession.judgeId == user_id
        )
    )
    scoring_session_result = await db.execute(scoring_session_query)
    scoring_session = scoring_session_result.scalar_one_or_none()

    # Import the SubmissionStatusEnum for proper comparison
    from app.modules.submissions.submissionForModule.models import SubmissionStatusEnum as ModuleSubmissionStatusEnum

    # Determine if the submission is actually completed (approved or rejected)
    is_submission_completed = submission.status in [ModuleSubmissionStatusEnum.approved, ModuleSubmissionStatusEnum.rejected]

    # Check if there are any submitted submittals (not just started)
    submitted_submittals_count = sum(1 for sub in submittal_submissions if sub.get("submission") and sub["submission"]["status"] != "started")
    has_submitted_content = submitted_submittals_count > 0

    scoring_status = {
        "isInReviewMode": False,
        "isCompleted": False
    }

    if scoring_session:
        scoring_status["isInReviewMode"] = scoring_session.isInReviewMode
        # Only mark as completed if ALL conditions are met:
        # 1. Scoring session is completed
        # 2. Submission is approved/rejected
        # 3. There are actual submitted submittals (not just started)
        scoring_status["isCompleted"] = (
            scoring_session.status == ScoreStatusEnum.COMPLETED and
            is_submission_completed and
            has_submitted_content
        )
    else:
        # If no scoring session exists, the scoring is definitely not completed
        scoring_status["isCompleted"] = False

    return {
        "module": {
            "id": module.id,
            "title": module.title,
            "points": module.points
        },
        "submission": {
            "id": submission.id,
            "moduleId": submission.module,
            "userId": submission.user,
            "userName": user.userName,
            # "userEmail": user.email,
            "status": submission.status.value if hasattr(submission.status, 'value') else str(submission.status),
            "point": submission.point,
            "createdAt": submission.createdAt,
            "updatedAt": submission.updatedAt,
            "submittedAt": submission.updatedAt
        },
        "submittals": submittal_submissions,
        "scoringStatus": scoring_status,
        "canScore": assignment.canScoreModules
    }


async def score_submittal_submission(
    db: AsyncSession,
    project_id: int,
    module_id: int,
    submission_for_submittal_id: int,
    user_id: int,
    comments: Optional[str] = None,
    status: Optional[str] = None
) -> dict:
    """
    Update comments and status for an individual SubmissionForSubmittal
    """
    # Verify judge has access to this project
    judge_assignment = await db.execute(select(ProjectJudge).filter(
        and_(
            ProjectJudge.projectId == project_id,
            ProjectJudge.judgeUserId == user_id,
            ProjectJudge.isActive == True,
            ProjectJudge.canScoreModules == True
        )
    ))
    assignment = judge_assignment.scalar_one_or_none()
    if not assignment:
        raise CustomError(status_code=403, message="You don't have permission to score submissions for this project")

    # Verify the submission exists and belongs to the correct module
    from app.modules.submissions.submissionForSubmittal.models import SubmissionForSubmittal

    submission_query = select(SubmissionForSubmittal).filter(
        and_(
            SubmissionForSubmittal.id == submission_for_submittal_id,
            SubmissionForSubmittal.module == module_id
        )
    )

    submission_result = await db.execute(submission_query)
    submission_for_submittal = submission_result.scalar_one_or_none()

    if not submission_for_submittal:
        raise CustomError(status_code=404, message="Submission not found or doesn't belong to this module")

    # Update the SubmissionForSubmittal record directly
    if comments is not None:
        submission_for_submittal.comment = comments

    if status is not None:
        # Validate status
        from app.modules.submissions.submissionForSubmittal.models import SubmissionStatusEnum
        if status not in [s.value for s in SubmissionStatusEnum]:
            raise CustomError(status_code=400, message=f"Invalid status: {status}")
        submission_for_submittal.status = status

    # submission_for_submittal.updatedAt = func.now()  # This is handled by the database automatically

    await db.commit()
    await db.refresh(submission_for_submittal)

    return {
        "id": submission_for_submittal.id,
        "submissionForSubmittalId": submission_for_submittal.id,
        "comments": submission_for_submittal.comment,
        "status": submission_for_submittal.status.value if hasattr(submission_for_submittal.status, 'value') else submission_for_submittal.status,
        "createdAt": submission_for_submittal.createdAt,
        "updatedAt": submission_for_submittal.updatedAt
    }


async def complete_module_scoring(
    db: AsyncSession,
    project_id: int,
    module_id: int,
    submission_id: int,
    user_id: int,
    is_approved: bool,
    points: Optional[int] = None,
    comments: Optional[str] = None
) -> dict:
    """
    Complete scoring for a module submission (approve or reject)
    """
    # Verify judge has access to this project
    judge_assignment = await db.execute(select(ProjectJudge).filter(
        and_(
            ProjectJudge.projectId == project_id,
            ProjectJudge.judgeUserId == user_id,
            ProjectJudge.isActive == True,
            ProjectJudge.canScoreModules == True
        )
    ))
    assignment = judge_assignment.scalar_one_or_none()
    if not assignment:
        raise CustomError(status_code=403, message="You don't have permission to score submissions for this project")

    # Get module details
    from app.modules.projects.relatedEntities.modules.models import Module
    module_result = await db.execute(select(Module).filter(
        and_(
            Module.id == module_id,
            Module.projectId == project_id
        )
    ))
    module = module_result.scalar_one_or_none()
    if not module:
        raise CustomError(status_code=404, message="Module not found")

    # Get submission details
    from app.modules.submissions.submissionForModule.models import SubmissionForModule
    from app.modules.submissions.submissionForModule.schemas import SubmissionStatusEnum

    submission_query = select(SubmissionForModule).filter(
        and_(
            SubmissionForModule.id == submission_id,
            SubmissionForModule.module == module_id
        )
    )

    submission_result = await db.execute(submission_query)
    submission = submission_result.scalar_one_or_none()

    if not submission:
        raise CustomError(status_code=404, message="Submission not found")

    # Check if submission is in pending status (only pending submissions can be approved/rejected)
    if submission.status != SubmissionStatusEnum.pending:
        raise CustomError(
            status_code=400,
            message=f"Cannot approve/reject submission. Current status is '{submission.status.value}'. Only pending submissions can be approved or rejected."
        )

    # Validate points
    if is_approved:
        if points is None:
            raise CustomError(status_code=400, message="Points must be provided for approved submissions")

        if points < 0:
            raise CustomError(status_code=400, message="Points cannot be negative")

        if points > module.points:
            raise CustomError(status_code=400, message=f"Points cannot exceed module maximum ({module.points})")
    else:
        # For rejected submissions, points are always 0
        points = 0

    # Update submission status
    submission.status = SubmissionStatusEnum.approved if is_approved else SubmissionStatusEnum.rejected
    submission.point = points
    if comments:
        submission.comment = comments
    submission.updatedAt = func.now()

    # Create point transaction if approved and points > 0
    transaction_id = None
    if is_approved and points > 0:
        from app.modules.pointTransactions.services import award_points_for_module_completion

        try:
            print("___________________________________________: calling award_points_for_module_completion:\n")
            transaction_result = await award_points_for_module_completion(
                db=db,
                submission_for_module_id=submission.id,
                points=points,
                judge_user_id=user_id,
                description=comments or f"Module completion: {module.title}"
            )
            transaction_id = transaction_result["transactionId"]
        except Exception as e:
            # If point transaction fails, we should still complete the submission
            # but log the error for investigation
            print(f"Warning: Failed to create point transaction: {str(e)}")
            # Continue with the submission completion

    # Create or update scoring session
    scoring_session_query = select(ModuleScoringSession).filter(
        and_(
            ModuleScoringSession.moduleId == module_id,
            ModuleScoringSession.judgeId == user_id
        )
    )
    scoring_session_result = await db.execute(scoring_session_query)
    scoring_session = scoring_session_result.scalar_one_or_none()

    if scoring_session:
        scoring_session.status = ScoreStatusEnum.COMPLETED
        scoring_session.completedAt = func.now()
    else:
        # Create a new session and mark it as completed
        new_session = ModuleScoringSession(
            moduleId=module_id,
            judgeId=user_id,
            projectJudgeId=assignment.id,
            status=ScoreStatusEnum.COMPLETED,
            isInReviewMode=True,  # Assume review was done
            reviewStartedAt=func.now(),
            completedAt=func.now()
        )
        db.add(new_session)

    await db.commit()

    if scoring_session:
        await db.refresh(scoring_session)
    await db.refresh(submission)

    return {
        "submissionId": submission.id,
        "moduleId": submission.module,
        "status": submission.status.value,
        "points": submission.point,
        "comments": submission.comment,
        "isApproved": is_approved,
        "updatedAt": submission.updatedAt,
        "transactionId": transaction_id
    }
