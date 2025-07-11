from fastapi import Request, Depends, APIRouter, Body
from sqlalchemy.ext.asyncio import AsyncSession
import json
from typing import Optional

from app.exceptions.models import CustomError
from app.database import get_db
from app.utils.get_auth import get_auth
from app.responses.models import Response
from app.responses.handler import create_response
from app.modules.projects.relatedEntities.modules.relatedEntities.requirements.services import (
    create_requirement, update_requirement, get_requirement, list_requirements, delete_requirement
)
from app.modules.projects.relatedEntities.modules.relatedEntities.requirements.schemas import (
    RequirementCreateRequest, RequirementCreateResponse, RequirementGetResponse, RequirementUpdateRequest
)

requirement_router = APIRouter()


@requirement_router.post("/create_requirement", response_model=Response[RequirementCreateResponse])
async def create_requirement_(
    request: Request,
    requirement_data: dict = Body(...),
    db: AsyncSession = Depends(get_db),
):
    try:
        validated_data = RequirementCreateRequest(**requirement_data)
    except Exception as e:
        raise CustomError(status_code=422, message=f"Validation error: {str(e)}")

    auth = get_auth(request)
    result = await create_requirement(
        db=db,
        user_id=int(auth["id"]),
        body=validated_data
    )
    return create_response(result=result, pydantic_model=RequirementCreateResponse, message="Requirement has created successfully")


@requirement_router.put("/update_requirement", response_model=Response[RequirementCreateResponse])
async def update_requirement_(
    request: Request,
    requirement_id: int,
    requirement_data: dict = Body(...),
    db: AsyncSession = Depends(get_db),
):
    try:
        validated_data = RequirementUpdateRequest(**requirement_data)
    except Exception as e:
        raise CustomError(status_code=422, message=f"Validation error: {str(e)}")

    auth = get_auth(request)
    result = await update_requirement(
        db=db,
        user_id=int(auth["id"]),
        requirement_id=requirement_id,
        body=validated_data
    )
    return create_response(result=result, pydantic_model=RequirementCreateResponse, message="Requirement has updated successfully")


@requirement_router.get("/get_requirement", response_model=Response[RequirementGetResponse])
async def get_requirement_(
    requirement_id: int,
    db: AsyncSession = Depends(get_db),
):
    result = await get_requirement(db=db, requirement_id=requirement_id)
    return create_response(result=result, pydantic_model=RequirementGetResponse, message="Requirement has retrieved successfully")


@requirement_router.get("/get_requirements", response_model=Response[list[RequirementGetResponse]])
async def list_requirements_(
    module_id: int,
    page: int = 1,
    limit: int = 10,
    db: AsyncSession = Depends(get_db)
):
    result = await list_requirements(db, module_id, page, limit)
    return create_response(
        result=result["data"], 
        pydantic_model=RequirementGetResponse, 
        message="Requirements have retrieved successfully", 
        meta_data=result["meta_data"]
    )


@requirement_router.delete("/delete_requirement", response_model=Response[dict])
async def delete_requirement_(
    request: Request,
    requirement_id: int,
    db: AsyncSession = Depends(get_db),
):
    auth = get_auth(request)
    result = await delete_requirement(
        db=db,
        user_id=int(auth["id"]),
        requirement_id=requirement_id
    )
    return create_response(result=result, pydantic_model=dict, message="Requirement has deleted successfully")
