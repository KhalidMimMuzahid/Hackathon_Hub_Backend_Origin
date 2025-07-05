
from fastapi import APIRouter, Depends, Request
from app.responses.models import Response
from app.modules.predefines.projectCategories.schemas import ProjectCategoryCreateResponse, ProjectCategoryCreateRequest, ProjectCategoryListResponse
from app.modules.predefines.projectCategories.services import create_project_category, list_project_categories
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db 
from app.responses.handler import create_response
from app.responses.models import Response
from typing import Optional
from app.utils.get_auth import get_auth
from app.utils.checkUserAccessApi import check_user_access_api
from app.common.types import UserRoleEnum
from app.modules.users.models import User

project_category_router = APIRouter()

@project_category_router.post("/create_project_category"
                     , response_model=Response[ProjectCategoryCreateResponse]
                     )
async def create_project_category_(request: Request,category: ProjectCategoryCreateRequest, db: AsyncSession = Depends(get_db)):
    auth = get_auth(request)
    # check_user_access_api(auth, "all")
    check_user_access_api(auth, [UserRoleEnum.admin])
    result =  await create_project_category(db= db, auth=auth, title=category.title)
    return create_response(result=result, pydantic_model=ProjectCategoryCreateResponse, message="Project category has created successfully")


@project_category_router.get("/get_project_categories"
                    #  , response_model=Response[list[ProjectCategoryListResponse]]
                     )
async def list_project_categories_(page:int=1, limit:int=10, title:str=None, db: AsyncSession = Depends(get_db)):
    result =  await list_project_categories(db, page, limit, title )
    return create_response(result=result["data"], pydantic_model=ProjectCategoryListResponse, message="Project Categories have retrieved successfully", meta_data=result["meta_data"] )
    
