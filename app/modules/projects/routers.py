from fastapi import Form, Request, APIRouter, Depends, File, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession
from app.responses.models import Response
from app.database import get_db 
from app.utils.get_auth import get_auth
from app.modules.projects.services import create_project, update_project, get_project
from app.modules.projects.schemas import ProjectPrivacy, DifficultyLevel, ProjectCreateResponse, ProjectUpdateResponse, ProjectGetResponse
import json
from typing import Optional
from app.exceptions.models import CustomError
from app.responses.handler import create_response
from app.modules.projects.relatedEntities.configurations.routers import projectConfiguration_router
from app.modules.projects.relatedEntities.arrangements.routers import arrangement_router
from app.modules.projects.relatedEntities.achievements.routers import achievement_router
from app.modules.projects.relatedEntities.rewards.routers import reward_router
project_router = APIRouter()



project_router.include_router(projectConfiguration_router, prefix="/project_configurations")
project_router.include_router(arrangement_router, prefix="/project_arrangements")
project_router.include_router(achievement_router, prefix="/project_achievements")
project_router.include_router(reward_router, prefix="/project_rewards")

@project_router.post("/create_project"
                     , response_model=Response[ProjectCreateResponse]
                     )
async def create_project_async (
    request: Request,
    db: AsyncSession = Depends(get_db),
    title: str = Form(...),
    description: str = Form(...),
    category: str = Form(...),
    supportEmail: str = Form(...),
    privacy: ProjectPrivacy = Form(...),  # ✅ Enum for validation
    difficultyLevel: DifficultyLevel = Form(...),  # ✅ Enum for validation

    points: int = Form(...),
    keywords: Optional[str] = Form("[]"),  # JSON string like '["ai", "ml"]'
    notePinnedForModules: Optional[str] = Form(None),
    thumbnailPhoto: Optional[UploadFile] = File(None)
):
    auth = get_auth(request)
    photos={
        "thumbnailPhoto": thumbnailPhoto,
    }
    # Remove None values before passing to service
    photos = {key: file for key, file in photos.items() if file is not None}
    
    try:
        keywords_list = json.loads(keywords) if keywords else []
    except json.JSONDecodeError:
        raise CustomError(status_code=422, message="Invalid keywords format. Must be a valid JSON list of strings.")
    result = await create_project(
        db=db,
        user_id=auth["id"],
        
        title=title,
        description=description,
        category=category.lower(),
        supportEmail=supportEmail,
        privacy=privacy.value,
        difficultyLevel=difficultyLevel.value,
        points=points,
        keywords=keywords_list,
        notePinnedForModules=notePinnedForModules,
        photos=photos,
    )
    return create_response(result=result, pydantic_model=ProjectCreateResponse, message="Project has created successfully")




@project_router.post("/update_project"
                     , response_model=Response[ProjectUpdateResponse]
                     )
async def update_project_async (
    request: Request,
    db: AsyncSession = Depends(get_db),
    project_id: int = Form(...),
    title: Optional[str] = Form(None),
    description: Optional[str] = Form(None),
    category: Optional[str] = Form(None),
    supportEmail: Optional[str] = Form(None),
    privacy: Optional[ProjectPrivacy] = Form(None),
    difficultyLevel:  Optional[ DifficultyLevel] = Form(None),

    points:Optional[int] = Form(None),
    keywords: Optional[str] = Form("[]"),  # JSON string like '["ai", "ml"]'
    notePinnedForModules: Optional[str] = Form(None),
    thumbnailPhoto: Optional[UploadFile] = File(None)
):
    auth = get_auth(request)
    photos={
        "thumbnailPhoto": thumbnailPhoto,
    }
    # Remove None values before passing to service
    photos = {key: file for key, file in photos.items() if file is not None}
    
    try:
        keywords_list = json.loads(keywords) if keywords else []
    except json.JSONDecodeError:
        raise CustomError(status_code=422, message="Invalid keywords format. Must be a valid JSON list of strings.")
    result = await update_project(
        db=db,
        project_id=project_id,
        user_id=auth["id"],
        title=title,
        description=description,
        category=category.lower(),
        supportEmail=supportEmail,
        privacy=privacy.value,
        difficultyLevel=difficultyLevel.value,
        points=points,
        keywords=keywords_list,
        notePinnedForModules=notePinnedForModules,
        photos=photos,
    )
    return create_response(result=result, pydantic_model=ProjectUpdateResponse, message="Project has updated successfully")


@project_router.get("/get_project"
                     , response_model=Response[ProjectUpdateResponse]
                     )
async def get_project_(
    project_id: int,
    db: AsyncSession = Depends(get_db),
):
    result = await get_project(db=db, project_id=project_id)
    return create_response(result=result, pydantic_model=ProjectUpdateResponse, message="Project has retrieved successfully")