from fastapi import APIRouter, Request, Depends, Body, Form, File, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from app.database import get_db
from app.utils.get_auth import get_auth
from app.responses.models import Response
from app.responses.handler import create_response
from app.exceptions.models import CustomError
from .services import (
    create_submittal_submission, 
    update_submittal_submission,
    get_user_submittal_submission, 
    get_user_submittal_submissions, 
    grade_submittal_submission
)
from .schemas import (
    SubmissionForSubmittalCreateRequest, 
    SubmissionForSubmittalCreateResponse,
    SubmissionForSubmittalGetResponse,
    SubmissionForSubmittalUpdateRequest,
    SubmissionForSubmittalUpdateResponse,
    SubmissionForSubmittalGradeRequest,
    SubmissionForSubmittalGradeResponse
)

submission_for_submittal_router = APIRouter()

@submission_for_submittal_router.post("/create_submission", response_model=Response[SubmissionForSubmittalCreateResponse])
async def create_submission_(
    request: Request,
    db: AsyncSession = Depends(get_db),
    payload: str = Form(...),
    file: Optional[UploadFile] = File(None)
):
    """
    Create a submittal submission for the authenticated user
    """
    try:
        import json
        auth = get_auth(request)
        user_id = int(auth["id"])

        # Parse and validate the JSON payload
        data = {}
        try:
            data = json.loads(payload)
        except Exception as e:
            raise CustomError(status_code=422, message="payload data validation failed")

        # Validate data using Pydantic schema
        validated_data = SubmissionForSubmittalCreateRequest(**data)
        
        result = await create_submittal_submission(
            db=db,
            user_id=user_id,
            submittal_id=validated_data.submittal_id,
            module_id=validated_data.module_id,
            project_id=validated_data.project_id,
            submission_text=validated_data.submission_text,
            submission_link=validated_data.submission_link,
            submission_file=file
        )
        
        return create_response(
            result=result,
            pydantic_model=SubmissionForSubmittalCreateResponse,
            message="Submittal submission created successfully"
        )
    except Exception as e:
        if isinstance(e, CustomError):
            raise e
        raise CustomError(status_code=500, message=f"Error creating submittal submission: {str(e)}")

@submission_for_submittal_router.put("/update_submission", response_model=Response[SubmissionForSubmittalUpdateResponse])
async def update_submission_(
    request: Request,
    submission_id: int,
    db: AsyncSession = Depends(get_db),
    payload: str = Form(...),
    file: Optional[UploadFile] = File(None)
):
    """
    Update a submittal submission
    """
    try:
        import json
        auth = get_auth(request)
        user_id = int(auth["id"])
        
        # Parse the JSON payload
        update_data = json.loads(payload)
        
        result = await update_submittal_submission(
            db=db,
            user_id=user_id,
            submission_id=submission_id,
            submission_text=update_data.get("submission_text"),
            submission_link=update_data.get("submission_link"),
            submission_file=file
        )
        
        return create_response(
            result=result,
            pydantic_model=SubmissionForSubmittalUpdateResponse,
            message="Submittal submission updated successfully"
        )
    except Exception as e:
        if isinstance(e, CustomError):
            raise e
        raise CustomError(status_code=500, message=f"Error updating submittal submission: {str(e)}")

@submission_for_submittal_router.get("/get_submission", response_model=Response[SubmissionForSubmittalGetResponse])
async def get_submission_(
    request: Request,
    submittal_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Get user's submission for a specific submittal
    """
    try:
        auth = get_auth(request)
        user_id = int(auth["id"])
        
        result = await get_user_submittal_submission(
            db=db,
            user_id=user_id,
            submittal_id=submittal_id
        )
        
        if not result:
            raise CustomError(status_code=404, message="Submittal submission not found")
        
        return create_response(
            result=result,
            pydantic_model=SubmissionForSubmittalGetResponse,
            message="Submittal submission retrieved successfully"
        )
    except Exception as e:
        if isinstance(e, CustomError):
            raise e
        raise CustomError(status_code=500, message=f"Error retrieving submittal submission: {str(e)}")

@submission_for_submittal_router.get("/get_my_submissions", response_model=Response[list[SubmissionForSubmittalGetResponse]])
async def get_my_submissions_(
    request: Request,
    module_id: Optional[int] = None,
    project_id: Optional[int] = None,
    db: AsyncSession = Depends(get_db)
):
    """
    Get all submittal submissions for the authenticated user
    """
    try:
        auth = get_auth(request)
        user_id = int(auth["id"])
        
        result = await get_user_submittal_submissions(
            db=db,
            user_id=user_id,
            module_id=module_id,
            project_id=project_id
        )
        
        return create_response(
            result=result,
            pydantic_model=SubmissionForSubmittalGetResponse,
            message="Submittal submissions retrieved successfully"
        )
    except Exception as e:
        raise CustomError(status_code=500, message=f"Error retrieving submittal submissions: {str(e)}")

@submission_for_submittal_router.put("/grade_submission", response_model=Response[SubmissionForSubmittalGradeResponse])
async def grade_submission_(
    request: Request,
    submission_id: int,
    grade_data: SubmissionForSubmittalGradeRequest = Body(...),
    db: AsyncSession = Depends(get_db)
):
    """
    Grade a submittal submission (typically by judges/scorers)
    """
    try:
        result = await grade_submittal_submission(
            db=db,
            submission_id=submission_id,
            comment=grade_data.comment,
            status=grade_data.status,
            point=grade_data.point,
            late_submission=grade_data.lateSubmission
        )
        
        return create_response(
            result=result,
            pydantic_model=SubmissionForSubmittalGradeResponse,
            message="Submittal submission graded successfully"
        )
    except Exception as e:
        if isinstance(e, CustomError):
            raise e
        raise CustomError(status_code=500, message=f"Error grading submittal submission: {str(e)}")
