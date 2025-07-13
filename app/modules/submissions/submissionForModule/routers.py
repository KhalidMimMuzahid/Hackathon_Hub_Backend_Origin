from fastapi import APIRouter, Request, Depends, Body
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from app.database import get_db
from app.utils.get_auth import get_auth
from app.responses.models import Response
from app.responses.handler import create_response
from app.exceptions.models import CustomError
from .services import start_module, get_user_module_submission, get_user_module_submissions, update_module_submission, complete_module
from .schemas import (
    SubmissionForModuleCreateRequest,
    SubmissionForModuleCreateResponse,
    SubmissionForModuleGetResponse,
    SubmissionForModuleUpdateRequest,
    SubmissionForModuleUpdateResponse,
    SubmissionForModuleCompleteRequest,
    SubmissionForModuleCompleteResponse
)

submission_for_module_router = APIRouter()

@submission_for_module_router.post("/start_module", response_model=Response[SubmissionForModuleCreateResponse])
async def start_module_(
    request: Request,
    module_data: SubmissionForModuleCreateRequest = Body(...),
    db: AsyncSession = Depends(get_db)
):
    """
    Start a module for the authenticated user
    """
    try:
        auth = get_auth(request)
        user_id = int(auth["id"])
        
        result = await start_module(
            db=db,
            user_id=user_id,
            module_id=module_data.module_id,
            project_id=module_data.project_id
        )
        
        return create_response(
            result=result,
            pydantic_model=SubmissionForModuleCreateResponse,
            message="Module started successfully"
        )
    except Exception as e:
        if isinstance(e, CustomError):
            raise e
        raise CustomError(status_code=500, message=f"Error starting module: {str(e)}")

@submission_for_module_router.post("/complete_module", response_model=Response[SubmissionForModuleCompleteResponse])
async def complete_module_(
    request: Request,
    module_data: SubmissionForModuleCompleteRequest = Body(...),
    db: AsyncSession = Depends(get_db)
):
    """
    Complete a module for the authenticated user (change status from 'started' to 'pending')
    """
    try:
        auth = get_auth(request)
        user_id = int(auth["id"])

        result = await complete_module(
            db=db,
            user_id=user_id,
            module_id=module_data.module_id,
            project_id=module_data.project_id
        )

        return create_response(
            result=result,
            pydantic_model=SubmissionForModuleCompleteResponse,
            message="Module completed successfully"
        )
    except Exception as e:
        if isinstance(e, CustomError):
            raise e
        raise CustomError(status_code=500, message=f"Error completing module: {str(e)}")

@submission_for_module_router.get("/get_module_submission", response_model=Response[SubmissionForModuleGetResponse])
async def get_module_submission_(
    request: Request,
    module_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Get user's submission for a specific module
    """
    try:
        auth = get_auth(request)
        user_id = int(auth["id"])
        
        result = await get_user_module_submission(
            db=db,
            user_id=user_id,
            module_id=module_id
        )
        
        if not result:
            raise CustomError(status_code=404, message="Module submission not found")
        
        return create_response(
            result=result,
            pydantic_model=SubmissionForModuleGetResponse,
            message="Module submission retrieved successfully"
        )
    except Exception as e:
        if isinstance(e, CustomError):
            raise e
        raise CustomError(status_code=500, message=f"Error retrieving module submission: {str(e)}")

@submission_for_module_router.get("/get_my_module_submissions", response_model=Response[list[SubmissionForModuleGetResponse]])
async def get_my_module_submissions_(
    request: Request,
    project_id: Optional[int] = None,
    db: AsyncSession = Depends(get_db)
):
    """
    Get all module submissions for the authenticated user
    """
    try:
        auth = get_auth(request)
        user_id = int(auth["id"])
        
        result = await get_user_module_submissions(
            db=db,
            user_id=user_id,
            project_id=project_id
        )
        
        return create_response(
            result=result,
            pydantic_model=SubmissionForModuleGetResponse,
            message="Module submissions retrieved successfully"
        )
    except Exception as e:
        raise CustomError(status_code=500, message=f"Error retrieving module submissions: {str(e)}")

@submission_for_module_router.put("/update_module_submission", response_model=Response[SubmissionForModuleUpdateResponse])
async def update_module_submission_(
    request: Request,
    submission_id: int,
    update_data: SubmissionForModuleUpdateRequest = Body(...),
    db: AsyncSession = Depends(get_db)
):
    """
    Update a module submission (typically by judges/scorers)
    """
    try:
        result = await update_module_submission(
            db=db,
            submission_id=submission_id,
            comment=update_data.comment,
            status=update_data.status,
            point=update_data.point,
            late_submission=update_data.lateSubmission
        )
        
        return create_response(
            result=result,
            pydantic_model=SubmissionForModuleUpdateResponse,
            message="Module submission updated successfully"
        )
    except Exception as e:
        if isinstance(e, CustomError):
            raise e
        raise CustomError(status_code=500, message=f"Error updating module submission: {str(e)}")
