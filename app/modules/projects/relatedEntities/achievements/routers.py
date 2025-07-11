from fastapi import Request, Depends, Form, APIRouter, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
import json
import re
from typing import Optional
from app.modules.projects.relatedEntities.achievements.schemas import (AchievementCreateRequest,
    AchievementCreateResponse, AchievementGetResponse)
from app.exceptions.models import CustomError
from app.modules.projects.relatedEntities.achievements.services import create_achievement, list_achievements, update_achievement
achievement_router = APIRouter()
from app.database import get_db
from app.utils.get_auth import get_auth
from app.responses.models import Response
from app.responses.handler import create_response

@achievement_router.post("/create_achievement"
                     ,response_model=Response[AchievementCreateResponse]
                     )
async def create_achievement_(
    request: Request,
    db: AsyncSession = Depends(get_db),
    payload: str = Form(...),
    thumbnailPhoto: Optional[UploadFile] = File(None),
):
    data = {}
    try:
        data = json.loads(payload)
        # if thumbnailPhoto:
        #     data["thumbnailPhoto"] = thumbnailPhoto.filename
    except Exception as e:
        raise CustomError(status_code=422, message="payload data validation failed")
    validated_data = AchievementCreateRequest(**data)
    auth = get_auth(request)
    photos={
        "thumbnailPhoto": thumbnailPhoto,
    }
    # Remove None values before passing to service
    photos = {key: file for key, file in photos.items() if file is not None}

    result = await create_achievement(
        db=db,
        user_id=int(auth["id"]),
        body=validated_data,
        photos=photos
    )
    return create_response(result=result, pydantic_model=AchievementCreateResponse, message="Achievement has created successfully")




@achievement_router.put("/update_achievement"
                     ,response_model=Response[AchievementCreateResponse]
                     )
async def update_achievement_(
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

    # Extract achievement ID
    achievement_id = data.get('id')
    if not achievement_id:
        raise CustomError(status_code=422, message="Achievement ID is required for update")

    validated_data = AchievementCreateRequest(**{k: v for k, v in data.items() if k != 'id'})
    auth = get_auth(request)
    photos={
        "thumbnailPhoto": thumbnailPhoto,
    }
    # Remove None values before passing to service
    photos = {key: file for key, file in photos.items() if file is not None}

    result = await update_achievement(
        db=db,
        user_id=int(auth["id"]),
        achievement_id=achievement_id,
        body=validated_data,
        photos=photos
    )
    return create_response(result=result, pydantic_model=AchievementCreateResponse, message="Achievement has updated successfully")


@achievement_router.get("/get_achievements"
                     , response_model=Response[list[AchievementGetResponse]]
                     )
async def list_achievements_(project_id: int, page:int=1, limit:int=10, db: AsyncSession = Depends(get_db)):
    result =  await list_achievements(db, page, limit, project_id )
    return create_response(result=result["data"], pydantic_model=AchievementGetResponse, message="Achievements have retrieved successfully", meta_data=result["meta_data"] )
