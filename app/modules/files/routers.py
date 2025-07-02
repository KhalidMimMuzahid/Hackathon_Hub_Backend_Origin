

from fastapi import APIRouter, Depends, File, UploadFile, Form, Response
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
# from modules.intersections.schemas import IntersectionCreateResponse, IntersectionListResponse, IntersectionCreateRequest
from app.database import get_db 
from app.modules.files.services import get_file_service

file_router = APIRouter()



@file_router.get("/get"
# , response_model=Response[list[IntersectionListResponse]]
)
async def get_file( id:str,db: AsyncSession = Depends(get_db)):
    result= await get_file_service(db, id=id)
    return result
    # return create_response(result=result["data"], pydantic_model=IntersectionListResponse, message="intersections have retrieved successfully", meta_data=result["meta_data"])
