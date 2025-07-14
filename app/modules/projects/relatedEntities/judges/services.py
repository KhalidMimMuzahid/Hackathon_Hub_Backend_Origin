from sqlalchemy.orm import Session
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import and_, or_
from typing import List, Optional
from datetime import datetime, timezone
from app.exceptions.models import CustomError
from .models import ProjectJudge
from .schemas import (
    ProjectJudgeCreateRequest,
    ProjectJudgeCreateResponse,
    ProjectJudgeUpdateRequest,
    ProjectJudgeUpdateResponse,
    ProjectJudgeListResponse,
    ProjectJudgeInvitationAcceptRequest,
    ProjectJudgeInvitationAcceptResponse,
    JudgePanelProjectResponse,
    JudgeInvitationSummary
)
from app.modules.users.models import User
from app.modules.projects.models import Project
from app.modules.users.models import User
from app.modules.projects.models import Project

# Helper functions for synchronous database operations
async def get_user_by_id(db: AsyncSession, user_id: int) -> User:
    """Get user by ID synchronously"""
    result = await db.query(User).filter(User.id == user_id).first()
    return result

async def get_project_by_id(db: AsyncSession, project_id: int) -> Project:
    """Get project by ID synchronously"""
    result= await db.query(Project).filter(Project.id == project_id).first()
    return result

async def create_project_judge( db: AsyncSession, body: ProjectJudgeCreateRequest, assigned_by_user_id: int) -> ProjectJudgeCreateResponse:
    """
    Create a new project judge assignment
    Only project creators and system admins can assign judges
    """
    # Verify the project exists and user has permission
    project = await get_project_by_id(db, body.projectId)
    if not project:
        raise CustomError(status_code=422, message="Project not found")

    # Check if user is project creator or admin
    assigned_by_user = get_user_by_id(db, assigned_by_user_id)
    if not assigned_by_user:
        raise CustomError(status_code=422, message="Assigned by user not found")
    
    if project.createdByUserId != assigned_by_user_id and assigned_by_user.role != "admin":
        raise CustomError(status_code=403, message="Only project creators and admins can assign judges")
    
    
    # Verify the judge user exists
    judge_user = await get_user_by_id(db, body.judgeUserId)
    if not judge_user:
        raise ValueError("Judge user not found")
    
    # # Check if judge is already assigned to this project
    # existing_judge = db.query(ProjectJudge).filter(
    #     and_(
    #         ProjectJudge.projectId == body.projectId,
    #         ProjectJudge.judgeUserId == body.judgeUserId,
    #         ProjectJudge.isActive == True
    #     )
    # ).first()
    
    # if existing_judge:
    #     raise ValueError("Judge is already assigned to this project")
    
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
    
    return ProjectJudgeCreateResponse.from_orm(project_judge)

async def get_project_judges(db: AsyncSession, project_id: int, user_id: int) -> List[ProjectJudgeListResponse]:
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
        raise ValueError("User not found")
    
    # Check permissions
    is_project_creator = project.createdByUserId == user_id
    is_admin = user.role == "admin"
    is_assigned_judge =  await db.query(ProjectJudge).filter(
        and_(
            ProjectJudge.projectId == project_id,
            ProjectJudge.judgeUserId == user_id,
            ProjectJudge.isActive == True
        )
    ).first() is not None
    
    if not (is_project_creator or is_admin or is_assigned_judge):
        raise CustomError(status_code=403, message="Access denied")
    
    # Get all judges for the project
    judges = await db.query(ProjectJudge).filter(
        and_(
            ProjectJudge.projectId == project_id
            # ProjectJudge.isActive == True
        )
    ).all()
    
    # Build response with user details
    result = []
    for judge in judges:
        judge_user = await get_user_by_id(db, judge.judgeUserId)
        assigned_by_user = await get_user_by_id(db, judge.assignedByUserId)
        
        result.append(ProjectJudgeListResponse(
            id=judge.id,
            projectId=judge.projectId,
            judgeUserId=judge.judgeUserId,
            judgeName=judge_user.name if judge_user else "Unknown",
            judgeUserName=judge_user.userName if judge_user else "unknown",
            judgePhotoUrl=judge_user.photoUrl if judge_user else None,
            assignedByUserId=judge.assignedByUserId,
            assignedByName=assigned_by_user.name if assigned_by_user else "Unknown",
            isActive=judge.isActive,
            canScoreModules=judge.canScoreModules,
            canViewAllSubmissions=judge.canViewAllSubmissions,
            invitationAccepted=judge.invitationAccepted,
            createdAt=judge.createdAt
        ))
    
    return result

def update_project_judge(db: Session, judge_id: int, request: ProjectJudgeUpdateRequest, user_id: int) -> ProjectJudgeUpdateResponse:
    """
    Update a project judge assignment
    Only project creators and admins can update
    """
    # Get the judge assignment
    project_judge = db.query(ProjectJudge).filter(ProjectJudge.id == judge_id).first()
    if not project_judge:
        raise ValueError("Judge assignment not found")
    
    # Verify permissions
    project = get_project_by_id(db, project_judge.projectId)
    user = get_user_by_id(db, user_id)
    
    if not (project.createdByUserId == user_id or user.role == "admin"):
        raise ValueError("Only project creators and admins can update judge assignments")
    
    # Update fields
    if request.isActive is not None:
        project_judge.isActive = request.isActive
    if request.canScoreModules is not None:
        project_judge.canScoreModules = request.canScoreModules
    if request.canViewAllSubmissions is not None:
        project_judge.canViewAllSubmissions = request.canViewAllSubmissions
    if request.invitationMessage is not None:
        project_judge.invitationMessage = request.invitationMessage
    
    db.commit()
    db.refresh(project_judge)
    
    return ProjectJudgeUpdateResponse.from_orm(project_judge)

def accept_judge_invitation(db: Session, request: ProjectJudgeInvitationAcceptRequest, user_id: int) -> ProjectJudgeInvitationAcceptResponse:
    """
    Accept or decline a judge invitation
    Only the invited judge can accept/decline
    """
    # Get the judge assignment
    project_judge = db.query(ProjectJudge).filter(
        and_(
            ProjectJudge.projectId == request.projectId,
            ProjectJudge.judgeUserId == user_id,
            ProjectJudge.isActive == True
        )
    ).first()
    
    if not project_judge:
        raise ValueError("Judge invitation not found")
    
    # Update invitation status
    project_judge.invitationAccepted = request.accept
    if request.accept:
        project_judge.invitationAcceptedAt = datetime.now(timezone.utc)
    else:
        project_judge.invitationAcceptedAt = None
        project_judge.isActive = False  # Deactivate if declined
    
    db.commit()
    db.refresh(project_judge)
    
    return ProjectJudgeInvitationAcceptResponse.from_orm(project_judge)

def get_user_judge_assignments(db: Session, user_id: int) -> List[ProjectJudgeListResponse]:
    """
    Get all judge assignments for a user
    """
    judges = db.query(ProjectJudge).filter(
        and_(
            ProjectJudge.judgeUserId == user_id,
            ProjectJudge.isActive == True
        )
    ).all()
    
    result = []
    for judge in judges:
        assigned_by_user = get_user_by_id(db, judge.assignedByUserId)
        judge_user = get_user_by_id(db, judge.judgeUserId)
        
        result.append(ProjectJudgeListResponse(
            id=judge.id,
            projectId=judge.projectId,
            judgeUserId=judge.judgeUserId,
            judgeName=judge_user.name if judge_user else "Unknown",
            judgeUserName=judge_user.userName if judge_user else "unknown",
            judgePhotoUrl=judge_user.photoUrl if judge_user else None,
            assignedByUserId=judge.assignedByUserId,
            assignedByName=assigned_by_user.name if assigned_by_user else "Unknown",
            isActive=judge.isActive,
            canScoreModules=judge.canScoreModules,
            canViewAllSubmissions=judge.canViewAllSubmissions,
            invitationAccepted=judge.invitationAccepted,
            createdAt=judge.createdAt
        ))
    
    return result

def remove_project_judge(db: Session, judge_id: int, user_id: int) -> bool:
    """
    Remove a judge from a project
    Only project creators and admins can remove judges
    """
    # Get the judge assignment
    project_judge = db.query(ProjectJudge).filter(ProjectJudge.id == judge_id).first()
    if not project_judge:
        raise ValueError("Judge assignment not found")
    
    # Verify permissions
    project = get_project_by_id(db, project_judge.projectId)
    user = get_user_by_id(db, user_id)
    
    if not (project.createdByUserId == user_id or user.role == "admin"):
        raise ValueError("Only project creators and admins can remove judge assignments")
    
    # Soft delete by setting isActive to False
    project_judge.isActive = False
    db.commit()
    
    return True

def get_judge_panel_projects(db: Session, user_id: int) -> List[JudgePanelProjectResponse]:
    """
    Get all projects where the user is assigned as a judge
    Returns detailed project information for the judge panel
    """
    judges = db.query(ProjectJudge).filter(
        and_(
            ProjectJudge.judgeUserId == user_id,
            ProjectJudge.isActive == True
        )
    ).all()

    result = []
    for judge in judges:
        project = get_project_by_id(db, judge.projectId)
        creator = get_user_by_id(db, project.createdByUserId) if project else None

        if project:
            result.append(JudgePanelProjectResponse(
                id=judge.id,
                projectId=judge.projectId,
                projectTitle=project.title,
                projectDescription=project.description,
                projectCreatorName=creator.name if creator else "Unknown",
                canScoreModules=judge.canScoreModules,
                canViewAllSubmissions=judge.canViewAllSubmissions,
                invitationAccepted=judge.invitationAccepted,
                invitationMessage=judge.invitationMessage,
                assignedAt=judge.createdAt
            ))

    return result

def get_judge_invitation_summary(db: Session, user_id: int) -> JudgeInvitationSummary:
    """
    Get summary of judge invitations for a user
    """
    judges = db.query(ProjectJudge).filter(
        and_(
            ProjectJudge.judgeUserId == user_id,
            ProjectJudge.isActive == True
        )
    ).all()

    total = len(judges)
    accepted = len([j for j in judges if j.invitationAccepted])
    pending = len([j for j in judges if not j.invitationAccepted])
    declined = 0  # Declined invitations are set to isActive=False

    return JudgeInvitationSummary(
        totalInvitations=total,
        pendingInvitations=pending,
        acceptedInvitations=accepted,
        declinedInvitations=declined
    )
