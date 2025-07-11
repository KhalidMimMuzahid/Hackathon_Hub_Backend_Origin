from fastapi import APIRouter, Request, Depends
from app.responses.models import Response
from app.modules.projects.relatedEntities.configurations.schemas import ProjectConfigurationCreateRequest, ProjectConfigurationCreateResponse, ProjectConfigurationGetResponse
from app.modules.projects.relatedEntities.configurations.services import create_project_configuration, get_project_configuration, update_project_configuration
from app.responses.handler import create_response
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db 
from app.utils.get_auth import get_auth

projectConfiguration_router = APIRouter()



@projectConfiguration_router.post("/create_project_configuration"
                     ,response_model=Response[ProjectConfigurationCreateResponse]
                     )
async def create_project_configuration_(
    request: Request,
    body: ProjectConfigurationCreateRequest,
    db: AsyncSession = Depends(get_db),
):
    auth = get_auth(request)
    result =  await create_project_configuration(db= db, user_id= int(auth["id"]), body=body)
    return create_response(result=result, pydantic_model=ProjectConfigurationCreateResponse, message="Project configuration has created successfully")


@projectConfiguration_router.put("/update_project_configuration"
                     ,response_model=Response[ProjectConfigurationCreateResponse]
                     )
async def update_project_configuration_(
    request: Request,
    body: ProjectConfigurationCreateRequest,
    db: AsyncSession = Depends(get_db),
):
    auth = get_auth(request)
    result =  await update_project_configuration(db= db, user_id= int(auth["id"]), body=body)
    return create_response(result=result, pydantic_model=ProjectConfigurationCreateResponse, message="Project configuration has updated successfully")


@projectConfiguration_router.get("/get_project_configuration"
                     ,response_model=Response[ProjectConfigurationGetResponse]
                     )
async def get_project_configuration_(
    project_id: int,
    db: AsyncSession = Depends(get_db),
):
    result =  await get_project_configuration(db= db, project_id= project_id)
    return create_response(result=result, pydantic_model=ProjectConfigurationCreateResponse, message="Project configuration has retrieved successfully")