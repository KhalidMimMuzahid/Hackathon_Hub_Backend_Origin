from fastapi import Request, Depends, Form, APIRouter, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
import json
from typing import Optional

from app.exceptions.models import CustomError
from app.database import get_db
from app.utils.get_auth import get_auth
from app.responses.models import Response
from app.responses.handler import create_response
from app.modules.projects.relatedEntities.modules.services import (
    create_module, update_module, get_module, list_modules, delete_module
)
from app.modules.projects.relatedEntities.modules.schemas import (
    ModuleCreateRequest, ModuleCreateResponse, ModuleGetResponse, ModuleUpdateRequest
)
from app.modules.projects.relatedEntities.modules.relatedEntities.requirements.routers import requirement_router
from app.modules.projects.relatedEntities.modules.relatedEntities.submittals.routers import submittal_router

module_router = APIRouter()

# Include sub-routers for requirements and submittals
module_router.include_router(requirement_router, prefix="/requirements")
module_router.include_router(submittal_router, prefix="/submittals")


@module_router.post("/create_module", response_model=Response[ModuleCreateResponse])
async def create_module_(
    request: Request,
    db: AsyncSession = Depends(get_db),
    payload: str = Form(...),
    thumbnailPhoto: Optional[UploadFile] = File(None),
):
    data = {}
    try:
        data = json.loads(payload)
    except Exception as e:
        raise CustomError(status_code=422, message="payload data validation failed")

    validated_data = ModuleCreateRequest(**data)
    auth = get_auth(request)
    photos = {
        "thumbnailPhoto": thumbnailPhoto,
    }
    # Remove None values before passing to service
    photos = {key: file for key, file in photos.items() if file is not None}

    result = await create_module(
        db=db,
        user_id=int(auth["id"]),
        body=validated_data,
        photos=photos
    )
    return create_response(result=result, pydantic_model=ModuleCreateResponse, message="Module has created successfully")


@module_router.put("/update_module", response_model=Response[ModuleCreateResponse])
async def update_module_(
    request: Request,
    db: AsyncSession = Depends(get_db),
    payload: str = Form(...),
    thumbnailPhoto: Optional[UploadFile] = File(None),
):
    data = {}
    try:
        data = json.loads(payload)
    except Exception as e:
        raise CustomError(status_code=422, message="payload data validation failed")

    # Extract module ID
    module_id = data.get('id')
    if not module_id:
        raise CustomError(status_code=422, message="Module ID is required for update")

    validated_data = ModuleUpdateRequest(**{k: v for k, v in data.items() if k != 'id'})
    auth = get_auth(request)
    photos = {
        "thumbnailPhoto": thumbnailPhoto,
    }
    # Remove None values before passing to service
    photos = {key: file for key, file in photos.items() if file is not None}

    result = await update_module(
        db=db,
        user_id=int(auth["id"]),
        module_id=module_id,
        body=validated_data,
        photos=photos
    )
    return create_response(result=result, pydantic_model=ModuleCreateResponse, message="Module has updated successfully")


@module_router.get("/get_module", response_model=Response[ModuleGetResponse])
async def get_module_(
    module_id: int,
    db: AsyncSession = Depends(get_db),
):
    result = await get_module(db=db, module_id=module_id)
    return create_response(result=result, pydantic_model=ModuleGetResponse, message="Module has retrieved successfully")


@module_router.get("/get_modules", response_model=Response[list[ModuleGetResponse]])
async def list_modules_(
    project_id: int,
    page: int = 1,
    limit: int = 10,
    db: AsyncSession = Depends(get_db)
):
    result = await list_modules(db, project_id, page, limit)
    return create_response(
        result=result["data"],
        pydantic_model=ModuleGetResponse,
        message="Modules have retrieved successfully",
        meta_data=result["meta_data"]
    )


@module_router.delete("/delete_module", response_model=Response[dict])
async def delete_module_(
    request: Request,
    module_id: int,
    db: AsyncSession = Depends(get_db),
):
    auth = get_auth(request)
    result = await delete_module(
        db=db,
        user_id=int(auth["id"]),
        module_id=module_id
    )
    return create_response(result=result, pydantic_model=dict, message="Module has deleted successfully")

