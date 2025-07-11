from fastapi import Request, Depends, Form, APIRouter, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
import json
import re
from typing import Optional

from app.exceptions.models import CustomError

from app.database import get_db
from app.utils.get_auth import get_auth
from app.responses.models import Response
from app.responses.handler import create_response
from app.modules.projects.relatedEntities.rewards.services import create_reward, list_rewards, update_reward
from app.modules.projects.relatedEntities.rewards.schemas import (RewardCreateRequest,
    RewardCreateResponse, RewardGetResponse)
reward_router = APIRouter()

@reward_router.post("/create_reward"
                     ,response_model=Response[RewardCreateResponse]
                     )
async def create_reward_(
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
    validated_data = RewardCreateRequest(**data)
    auth = get_auth(request)
    photos={
        "thumbnailPhoto": thumbnailPhoto,
    }
    # Remove None values before passing to service
    photos = {key: file for key, file in photos.items() if file is not None}

    result = await create_reward(
        db=db,
        user_id=int(auth["id"]),
        body=validated_data,
        photos=photos
    )
    return create_response(result=result, pydantic_model=RewardCreateResponse, message="Reward has created successfully")




@reward_router.put("/update_reward"
                     ,response_model=Response[RewardCreateResponse]
                     )
async def update_reward_(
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

    # Extract reward ID
    reward_id = data.get('id')
    if not reward_id:
        raise CustomError(status_code=422, message="Reward ID is required for update")

    validated_data = RewardCreateRequest(**{k: v for k, v in data.items() if k != 'id'})
    auth = get_auth(request)
    photos={
        "thumbnailPhoto": thumbnailPhoto,
    }
    # Remove None values before passing to service
    photos = {key: file for key, file in photos.items() if file is not None}

    result = await update_reward(
        db=db,
        user_id=int(auth["id"]),
        reward_id=reward_id,
        body=validated_data,
        photos=photos
    )
    return create_response(result=result, pydantic_model=RewardCreateResponse, message="Reward has updated successfully")


@reward_router.get("/get_rewards"
                     , response_model=Response[list[RewardGetResponse]]
                     )
async def list_rewards_(project_id: int, page:int=1, limit:int=10, db: AsyncSession = Depends(get_db)):
    result =  await list_rewards(db, page, limit, project_id )
    return create_response(result=result["data"], pydantic_model=RewardGetResponse, message="Rewards have retrieved successfully", meta_data=result["meta_data"] )
