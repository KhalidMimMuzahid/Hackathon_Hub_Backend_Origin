from fastapi import Form, Request, APIRouter, Depends, File, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession
from app.responses.models import Response
from app.database import get_db 
from app.utils.get_auth import get_auth
from app.modules.projects.services import create_project, update_project, get_project, get_projects_list
from app.modules.projects.schemas import ProjectPrivacy, DifficultyLevel, ProjectCreateResponse, ProjectUpdateResponse, ProjectGetResponse, ProjectsListResponse
import json
from typing import Optional
from app.exceptions.models import CustomError
from app.responses.handler import create_response
from app.modules.projects.relatedEntities.configurations.routers import projectConfiguration_router
from app.modules.projects.relatedEntities.arrangements.routers import arrangement_router
from app.modules.projects.relatedEntities.achievements.routers import achievement_router
from app.modules.projects.relatedEntities.rewards.routers import reward_router
from app.modules.projects.relatedEntities.modules.routers import module_router
from app.modules.projects.relatedEntities.judges.router import judgeRouter
project_router = APIRouter()



project_router.include_router(projectConfiguration_router, prefix="/project_configurations")
project_router.include_router(arrangement_router, prefix="/project_arrangements")
project_router.include_router(achievement_router, prefix="/project_achievements")
project_router.include_router(reward_router, prefix="/project_rewards")
project_router.include_router(module_router, prefix="/project_modules")
project_router.include_router(judgeRouter, prefix="/project_judges")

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
    id: Optional[int] = Form(None),  # Accept both id and project_id
    project_id: Optional[int] = Form(None),
    title: Optional[str] = Form(None),
    description: Optional[str] = Form(None),
    category: Optional[str] = Form(None),
    categoryId: Optional[int] = Form(None),  # Accept categoryId from frontend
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

    # Determine the actual project_id (frontend sends 'id', backend expects 'project_id')
    actual_project_id = id if id is not None else project_id
    if actual_project_id is None:
        raise CustomError(status_code=422, message="Project ID is required")

    # Handle categoryId from frontend
    if categoryId is not None and category is None:
        # Get category name from categoryId
        from app.modules.predefines.projectCategories.models import PredefinedProjectCategory
        from sqlalchemy.future import select
        try:
            query = select(PredefinedProjectCategory.title).where(PredefinedProjectCategory.id == categoryId)
            result = await db.execute(query)
            category = result.scalar_one_or_none()
        except:
            category = None

    try:
        keywords_list = json.loads(keywords) if keywords else []
    except json.JSONDecodeError:
        raise CustomError(status_code=422, message="Invalid keywords format. Must be a valid JSON list of strings.")

    try:
        result = await update_project(
            db=db,
            project_id=actual_project_id,
            user_id=auth["id"],
            title=title,
            description=description,
            category=category.lower() if category else None,
            supportEmail=supportEmail,
            privacy=privacy.value if privacy else None,
            difficultyLevel=difficultyLevel.value if difficultyLevel else None,
            points=points,
            keywords=keywords_list,
            notePinnedForModules=notePinnedForModules,
            photos=photos,
        )
        return create_response(result=result, pydantic_model=ProjectUpdateResponse, message="Project has updated successfully")
    except Exception as e:
        print(f"Error in update_project_async: {e}")
        import traceback
        traceback.print_exc()
        raise CustomError(status_code=500, message=f"Error updating project: {str(e)}")


@project_router.get("/get_project"
                     , response_model=Response[ProjectUpdateResponse]
                     )
async def get_project_(
    request: Request,
    project_id: int,
    db: AsyncSession = Depends(get_db),
):
    # Get authentication info (this will validate the token)
    auth = get_auth(request)
    user_id = int(auth["id"])

    result = await get_project(db=db, project_id=project_id)
    return create_response(result=result, pydantic_model=ProjectUpdateResponse, message="Project has retrieved successfully")

@project_router.get("/get_projects", response_model=Response[ProjectsListResponse])
async def get_projects_(
    request: Request,
    db: AsyncSession = Depends(get_db),
    category: Optional[str] = None,
    privacy: Optional[str] = None,
    difficulty_level: Optional[str] = None,
    created_by_user_id: Optional[int] = None,
    keyword: Optional[str] = None,
    page: int = 1,
    limit: int = 10
):
    """
    Get paginated list of projects with optional filtering
    """
    try:
        auth = get_auth(request)
        user_id = int(auth["id"])

        result = await get_projects_list(
            db=db,
            user_id=user_id,
            category=category,
            privacy=privacy,
            difficulty_level=difficulty_level,
            created_by_user_id=created_by_user_id,
            keyword=keyword,
            page=page,
            limit=limit
        )

        return create_response(
            result=result,
            pydantic_model=ProjectsListResponse,
            message="Projects retrieved successfully"
        )
    except Exception as e:
        raise CustomError(status_code=500, message=f"Error retrieving projects: {str(e)}")