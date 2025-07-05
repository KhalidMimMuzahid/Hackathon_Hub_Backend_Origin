
from fastapi import APIRouter, Depends, Request
from app.responses.models import Response
from app.modules.predefines.projectCategories.schemas import ProjectCategoryCreateResponse, ProjectCategoryCreateRequest
from app.modules.predefines.projectCategories.services import create_project_category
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

