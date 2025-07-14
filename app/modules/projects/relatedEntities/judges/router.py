from fastapi import APIRouter, Depends, Request, Body, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.utils.get_auth import get_auth
from app.responses.models import Response
from app.responses.handler import create_response
from app.exceptions.models import CustomError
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
from .services import (
    create_project_judge,
    get_project_judges,
    update_project_judge,
    accept_judge_invitation,
    get_user_judge_assignments,
    remove_project_judge,
    get_judge_panel_projects,
    get_judge_invitation_summary
)

router = APIRouter(prefix="/judges", tags=["Project Judges"])

@router.post("/assign", response_model=Response[ProjectJudgeCreateResponse])
async def assign_judge(
    request: ProjectJudgeCreateRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_auth)
):
    """
    Assign a judge to a project
    Only project creators and admins can assign judges
    """
    try:
        result = create_project_judge(db, request, current_user["id"])
        return create_response(
            data=result,
            message="Judge assigned successfully",
            status_code=201
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/{project_id}", response_model=Response[List[ProjectJudgeListResponse]])
async def get_judges_for_project(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_auth)
):
    """
    Get all judges for a project
    Only project creators, assigned judges, and admins can view
    """
    try:
        result = get_project_judges(db, project_id, current_user["id"])
        return create_response(
            data=result,
            message="Judges retrieved successfully"
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="Internal server error")

@router.put("/{judge_id}", response_model=Response[ProjectJudgeUpdateResponse])
async def update_judge_permissions(
    judge_id: int,
    request: ProjectJudgeUpdateRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_auth)
):
    """
    Update judge permissions and settings
    Only project creators and admins can update
    """
    try:
        result = update_project_judge(db, judge_id, request, current_user["id"])
        return create_response(
            data=result,
            message="Judge updated successfully"
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="Internal server error")

@router.delete("/{judge_id}", response_model=Response[bool])
async def remove_judge(
    judge_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_auth)
):
    """
    Remove a judge from a project
    Only project creators and admins can remove judges
    """
    try:
        result = remove_project_judge(db, judge_id, current_user["id"])
        return create_response(
            data=result,
            message="Judge removed successfully"
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="Internal server error")

@router.post("/invitation/accept", response_model=Response[ProjectJudgeInvitationAcceptResponse])
async def accept_invitation(
    request: ProjectJudgeInvitationAcceptRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_auth)
):
    """
    Accept or decline a judge invitation
    Only the invited judge can accept/decline
    """
    try:
        result = accept_judge_invitation(db, request, current_user["id"])
        return create_response(
            data=result,
            message="Invitation response recorded successfully"
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/my-assignments", response_model=Response[List[ProjectJudgeListResponse]])
async def get_my_judge_assignments(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_auth)
):
    """
    Get all judge assignments for the current user
    Returns projects where the user is assigned as a judge
    """
    try:
        result = get_user_judge_assignments(db, current_user["id"])
        return create_response(
            data=result,
            message="Judge assignments retrieved successfully"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/panel/projects", response_model=Response[List[JudgePanelProjectResponse]])
async def get_judge_panel_projects_endpoint(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_auth)
):
    """
    Get all projects where the current user is assigned as a judge
    For the judge panel dashboard
    """
    try:
        result = get_judge_panel_projects(db, current_user["id"])
        return create_response(
            data=result,
            message="Judge panel projects retrieved successfully"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/panel/summary", response_model=Response[JudgeInvitationSummary])
async def get_judge_panel_summary_endpoint(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_auth)
):
    """
    Get summary of judge invitations for the current user
    """
    try:
        result = get_judge_invitation_summary(db, current_user["id"])
        return create_response(
            data=result,
            message="Judge invitation summary retrieved successfully"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail="Internal server error")
