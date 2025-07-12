from fastapi import APIRouter, Request, Depends, Body
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.utils.get_auth import get_auth
from app.responses.models import Response
from app.responses.handler import create_response
from app.exceptions.models import CustomError
from .services import start_project, get_user_project_submission, get_user_project_submissions, update_project_submission
from .schemas import (
    SubmissionForProjectCreateRequest, 
    SubmissionForProjectCreateResponse,
    SubmissionForProjectGetResponse,
    SubmissionForProjectUpdateRequest,
    SubmissionForProjectUpdateResponse
)

submission_for_project_router = APIRouter()

@submission_for_project_router.post("/start_project", response_model=Response[SubmissionForProjectCreateResponse])
async def start_project_(
    request: Request,
    project_data: SubmissionForProjectCreateRequest = Body(...),
    db: AsyncSession = Depends(get_db)
):
    """
    Start a project for the authenticated user
    """
    try:
        auth = get_auth(request)
        user_id = int(auth["id"])
        
        result = await start_project(
            db=db,
            user_id=user_id,
            project_id=project_data.project_id
        )
        
        return create_response(
            result=result,
            pydantic_model=SubmissionForProjectCreateResponse,
            message="Project started successfully"
        )
    except Exception as e:
        if isinstance(e, CustomError):
            raise e
        raise CustomError(status_code=500, message=f"Error starting project: {str(e)}")

@submission_for_project_router.get("/get_project_submission", response_model=Response[SubmissionForProjectGetResponse])
async def get_project_submission_(
    request: Request,
    project_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Get user's submission for a specific project
    """
    try:
        auth = get_auth(request)
        user_id = int(auth["id"])
        
        result = await get_user_project_submission(
            db=db,
            user_id=user_id,
            project_id=project_id
        )
        
        if not result:
            raise CustomError(status_code=404, message="Project submission not found")
        
        return create_response(
            result=result,
            pydantic_model=SubmissionForProjectGetResponse,
            message="Project submission retrieved successfully"
        )
    except Exception as e:
        if isinstance(e, CustomError):
            raise e
        raise CustomError(status_code=500, message=f"Error retrieving project submission: {str(e)}")

@submission_for_project_router.get("/get_my_project_submissions", response_model=Response[list[SubmissionForProjectGetResponse]])
async def get_my_project_submissions_(
    request: Request,
    db: AsyncSession = Depends(get_db)
):
    """
    Get all project submissions for the authenticated user
    """
    try:
        auth = get_auth(request)
        user_id = int(auth["id"])
        
        result = await get_user_project_submissions(
            db=db,
            user_id=user_id
        )
        
        return create_response(
            result=result,
            pydantic_model=list[SubmissionForProjectGetResponse],
            message="Project submissions retrieved successfully"
        )
    except Exception as e:
        raise CustomError(status_code=500, message=f"Error retrieving project submissions: {str(e)}")

@submission_for_project_router.put("/update_project_submission", response_model=Response[SubmissionForProjectUpdateResponse])
async def update_project_submission_(
    request: Request,
    submission_id: int,
    update_data: SubmissionForProjectUpdateRequest = Body(...),
    db: AsyncSession = Depends(get_db)
):
    """
    Update a project submission (typically by judges/scorers)
    """
    try:
        result = await update_project_submission(
            db=db,
            submission_id=submission_id,
            comment=update_data.comment,
            status=update_data.status,
            point=update_data.point,
            late_submission=update_data.lateSubmission
        )
        
        return create_response(
            result=result,
            pydantic_model=SubmissionForProjectUpdateResponse,
            message="Project submission updated successfully"
        )
    except Exception as e:
        if isinstance(e, CustomError):
            raise e
        raise CustomError(status_code=500, message=f"Error updating project submission: {str(e)}")
