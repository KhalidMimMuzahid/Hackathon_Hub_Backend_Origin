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

    # Get project modules (this would need to be implemented based on your modules model)
    # For now, I'll create a placeholder structure
    modules = []
    # TODO: Replace with actual module query when modules model is available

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
