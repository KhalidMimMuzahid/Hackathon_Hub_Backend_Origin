from fastapi import APIRouter, Request, Depends
from app.responses.models import Response
from app.modules.projects.relatedEntities.arrangements.schemas import ArrangementCreateRequest, ArrangementCreateResponse, ArrangementGetResponse
from app.modules.projects.relatedEntities.arrangements.services import create_arrangement, get_arrangement, update_arrangement
from app.database import get_db 
from app.utils.get_auth import get_auth
from sqlalchemy.ext.asyncio import AsyncSession
from app.responses.handler import create_response
arrangement_router = APIRouter()

@arrangement_router.post("/create_arrangement"
                     ,response_model=Response[ArrangementCreateResponse]
                     )
async def create_arrangement_(
    request: Request,
    body: ArrangementCreateRequest,
    db: AsyncSession = Depends(get_db),
):
    auth = get_auth(request)
    result =  await create_arrangement(db= db, user_id= int(auth["id"]), body=body)
    return create_response(result=result, pydantic_model=ArrangementCreateResponse, message="Arrangement has created successfully")



@arrangement_router.put("/update_arrangement"
                     ,response_model=Response[ArrangementCreateResponse]
                     )
async def update_arrangement_(
    request: Request,
    body: ArrangementCreateRequest,
    db: AsyncSession = Depends(get_db),
):
    auth = get_auth(request)
    result =  await update_arrangement(db= db, user_id= int(auth["id"]), body=body)
    return create_response(result=result, pydantic_model=ArrangementCreateResponse, message="Arrangement has updated successfully")


@arrangement_router.get("/get_arrangement"
                     ,response_model=Response[ArrangementGetResponse]
                     )
async def get_arrangement_(
    project_id: int,
    db: AsyncSession = Depends(get_db),
):
    result =  await get_arrangement(db= db, project_id= project_id)
    return create_response(result=result, pydantic_model=ArrangementGetResponse, message="Arrangement has retrieved successfully")