from fastapi import Request, Depends, APIRouter, Body
from sqlalchemy.ext.asyncio import AsyncSession
import json
from typing import Optional

from app.exceptions.models import CustomError
from app.database import get_db
from app.utils.get_auth import get_auth
from app.responses.models import Response
from app.responses.handler import create_response
from app.modules.projects.relatedEntities.modules.relatedEntities.submittals.services import (
    create_submittal, update_submittal, get_submittal, list_submittals, delete_submittal
)
from app.modules.projects.relatedEntities.modules.relatedEntities.submittals.schemas import (
    SubmittalCreateRequest, SubmittalCreateResponse, SubmittalGetResponse, SubmittalUpdateRequest
)

submittal_router = APIRouter()


@submittal_router.post("/create_submittal", response_model=Response[SubmittalCreateResponse])
async def create_submittal_(
    request: Request,
    submittal_data: dict = Body(...),
    db: AsyncSession = Depends(get_db),
):
    try:
        validated_data = SubmittalCreateRequest(**submittal_data)
    except Exception as e:
        raise CustomError(status_code=422, message=f"Validation error: {str(e)}")

    auth = get_auth(request)
    result = await create_submittal(
        db=db,
        user_id=int(auth["id"]),
        body=validated_data
    )
    return create_response(result=result, pydantic_model=SubmittalCreateResponse, message="Submittal has created successfully")


@submittal_router.put("/update_submittal", response_model=Response[SubmittalCreateResponse])
async def update_submittal_(
    request: Request,
    submittal_id: int,
    submittal_data: dict = Body(...),
    db: AsyncSession = Depends(get_db),
):
    try:
        validated_data = SubmittalUpdateRequest(**submittal_data)
    except Exception as e:
        raise CustomError(status_code=422, message=f"Validation error: {str(e)}")

    auth = get_auth(request)
    result = await update_submittal(
        db=db,
        user_id=int(auth["id"]),
        submittal_id=submittal_id,
        body=validated_data
    )
    return create_response(result=result, pydantic_model=SubmittalCreateResponse, message="Submittal has updated successfully")


@submittal_router.get("/get_submittal", response_model=Response[SubmittalGetResponse])
async def get_submittal_(
    submittal_id: int,
    db: AsyncSession = Depends(get_db),
):
    result = await get_submittal(db=db, submittal_id=submittal_id)
    return create_response(result=result, pydantic_model=SubmittalGetResponse, message="Submittal has retrieved successfully")


@submittal_router.get("/get_submittals", response_model=Response[list[SubmittalGetResponse]])
async def list_submittals_(
    module_id: int,
    page: int = 1,
    limit: int = 10,
    db: AsyncSession = Depends(get_db)
):
    result = await list_submittals(db, module_id, page, limit)
    return create_response(
        result=result["data"], 
        pydantic_model=SubmittalGetResponse, 
        message="Submittals have retrieved successfully", 
        meta_data=result["meta_data"]
    )


@submittal_router.delete("/delete_submittal", response_model=Response[dict])
async def delete_submittal_(
    request: Request,
    submittal_id: int,
    db: AsyncSession = Depends(get_db),
):
    auth = get_auth(request)
    result = await delete_submittal(
        db=db,
        user_id=int(auth["id"]),
        submittal_id=submittal_id
    )
    return create_response(result=result, pydantic_model=dict, message="Submittal has deleted successfully")
