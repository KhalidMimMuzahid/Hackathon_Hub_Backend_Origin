from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from app.database import get_db
from app.utils.get_auth import get_auth
from app.responses.models import Response
from app.responses.handler import create_response
from .schemas import (
    ProjectJudgeCreateRequest,
    ProjectJudgeCreateResponse,
    ProjectJudgeUpdateRequest,
    ProjectJudgeUpdateResponse,
    ProjectJudgeListResponse,
    ProjectJudgeInvitationAcceptRequest,
    ProjectJudgeInvitationAcceptResponse,
    JudgePanelProjectResponse,
    JudgeInvitationSummary,
    SubmissionScoreRequest,
    BulkScoreRequest,
    ReviewModeRequest,
    FinalizeScoresRequest
)
from .services import (
    create_project_judge,
    get_project_judges,
    update_project_judge,
    accept_judge_invitation,
    get_user_judge_assignments,
    remove_project_judge,
    get_judge_panel_projects,
    get_judge_invitation_summary,
    get_judge_projects_for_scoring,
    get_project_modules_for_scoring,
    get_module_submissions_for_scoring,
    submit_submission_score,
    submit_bulk_scores,
    toggle_review_mode,
    finalize_module_scores
)

judgeRouter = APIRouter()





@judgeRouter.post("/assign", response_model=Response[ProjectJudgeCreateResponse])
async def assign_judge(
    request: Request,
    body: ProjectJudgeCreateRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    Assign a judge to a project
    Only project creators and admins can assign judges
    """
    auth = get_auth(request)
    result = await create_project_judge(db, body=body, assigned_by_user_id = int(auth["id"]))
    return create_response(result=result, pydantic_model=ProjectJudgeCreateResponse, message="Judge assigned successfully")


@judgeRouter.get("/{project_id}", response_model=Response[List[ProjectJudgeListResponse]])
async def get_judges_for_project(
    project_id: int,
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    """
    Get all judges for a project
    Only project creators, assigned judges, and admins can view
    """
    print("----------")
    auth = get_auth(request)
    result = await get_project_judges(db, project_id, user_id=int(auth["id"]))
    return create_response(result=result, pydantic_model=ProjectJudgeListResponse, message="Judges retrieved successfully")




@judgeRouter.put("/{judge_id}", response_model=Response[ProjectJudgeUpdateResponse])
async def update_judge_permissions(
    request: Request,
    judge_id: int,
    body: ProjectJudgeUpdateRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    Update judge permissions and settings
    Only project creators and admins can update
    """
    auth = get_auth(request)
    result = await update_project_judge(db, judge_id, request=body, user_id=int(auth["id"]))
    return create_response(result=result, pydantic_model=ProjectJudgeUpdateResponse, message="Judge updated successfully")



@judgeRouter.delete("/{judge_id}", response_model=Response[bool])
async def remove_judge(
    judge_id: int,
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    """
    Remove a judge from a project
    Only project creators and admins can remove judges
    """
    auth = get_auth(request)
    result = await remove_project_judge(db, judge_id, int(auth["id"]))
    return create_response(result=result, message="Judge removed successfully")

@judgeRouter.post("/invitation/accept", response_model=Response[ProjectJudgeInvitationAcceptResponse])
async def accept_invitation(
    request_obj: Request,
    body: ProjectJudgeInvitationAcceptRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    Accept or decline a judge invitation
    Only the invited judge can accept/decline
    """
    auth = get_auth(request_obj)
    result = await accept_judge_invitation(db, body, int(auth["id"]))
    return create_response(result=result, pydantic_model=ProjectJudgeInvitationAcceptResponse, message="Invitation response recorded successfully")

@judgeRouter.get("/my-assignments", response_model=Response[List[ProjectJudgeListResponse]])
async def get_my_judge_assignments(
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    """
    Get all judge assignments for the current user
    Returns projects where the user is assigned as a judge
    """
    auth = get_auth(request)
    result = await get_user_judge_assignments(db, int(auth["id"]))
    return create_response(result=result, pydantic_model=ProjectJudgeListResponse, message="Judge assignments retrieved successfully")

@judgeRouter.get("/panel/projects", response_model=Response[List[JudgePanelProjectResponse]])
async def get_judge_panel_projects_endpoint(
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    """
    Get all projects where the current user is assigned as a judge
    For the judge panel dashboard
    """
    auth = get_auth(request)
    result = await get_judge_panel_projects(db, int(auth["id"]))
    return create_response(result=result, pydantic_model=JudgePanelProjectResponse, message="Judge panel projects retrieved successfully")

@judgeRouter.get("/panel/summary", response_model=Response[JudgeInvitationSummary])
async def get_judge_panel_summary_endpoint(
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    """
    Get summary of judge invitations for the current user
    """
    auth = get_auth(request)
    result = await get_judge_invitation_summary(db, int(auth["id"]))
    return create_response(result=result, pydantic_model=JudgeInvitationSummary, message="Judge invitation summary retrieved successfully")


# ============================================================================
# SCORING SYSTEM ENDPOINTS
# ============================================================================

@judgeRouter.get("/scoring/projects", response_model=Response[List[dict]])
async def get_scoring_projects(
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    """
    Get all projects where the current user can score as a judge
    """
    auth = get_auth(request)
    result = await get_judge_projects_for_scoring(db, int(auth["id"]))
    return create_response(result=result, message="Scoring projects retrieved successfully")


@judgeRouter.get("/scoring/projects/{project_id}/modules", response_model=Response[List[dict]])
async def get_project_scoring_modules(
    project_id: int,
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    """
    Get all modules for a project with scoring progress
    """
    auth = get_auth(request)
    result = await get_project_modules_for_scoring(db, project_id, int(auth["id"]))
    return create_response(result=result, message="Project modules for scoring retrieved successfully")


@judgeRouter.get("/scoring/modules/{module_id}", response_model=Response[dict])
async def get_module_scoring_interface(
    module_id: int,
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    """
    Get module submissions for scoring interface
    """
    auth = get_auth(request)
    result = await get_module_submissions_for_scoring(db, module_id, int(auth["id"]))
    return create_response(result=result, message="Module submissions for scoring retrieved successfully")


@judgeRouter.post("/scoring/submit", response_model=Response[dict])
async def submit_score(
    score_request: SubmissionScoreRequest,
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    """
    Submit a score for a specific submission
    """
    auth = get_auth(request)
    result = await submit_submission_score(db, score_request, int(auth["id"]))
    return create_response(result=result, message="Score submitted successfully")


@judgeRouter.post("/scoring/bulk-submit", response_model=Response[dict])
async def submit_bulk_scores_endpoint(
    bulk_request: BulkScoreRequest,
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    """
    Submit multiple scores at once and optionally move to review mode
    """
    auth = get_auth(request)
    result = await submit_bulk_scores(db, bulk_request, int(auth["id"]))
    return create_response(result=result, message="Bulk scores submitted successfully")


@judgeRouter.post("/scoring/review-mode", response_model=Response[dict])
async def toggle_review_mode_endpoint(
    review_request: ReviewModeRequest,
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    """
    Enter or exit review mode for a module
    """
    auth = get_auth(request)
    result = await toggle_review_mode(db, review_request, int(auth["id"]))
    return create_response(result=result, message="Review mode updated successfully")


@judgeRouter.post("/scoring/finalize", response_model=Response[dict])
async def finalize_scores_endpoint(
    finalize_request: FinalizeScoresRequest,
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    """
    Finalize all scores for a module (complete the scoring process)
    """
    auth = get_auth(request)
    result = await finalize_module_scores(db, finalize_request, int(auth["id"]))
    return create_response(result=result, message="Scores finalized successfully")
