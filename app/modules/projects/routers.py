from fastapi import Form, Request, APIRouter, Depends, File, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession
# from app.modules.users.schemas import (UserCreateRequest, UserCreateResponse,
#     UserLoggedInStatusResponse, UserLoginRequest, UserLogInResponse, ChangeUsernameRequest, ChangeUsernameResponse, ProfileUpdateRequest, UserProfileUpdateResponse)
# from app.modules.users.services import create_user, login_user, check_logged_in_status_service, change_username, update_user_profile
from app.database import get_db 
from app.utils.get_auth import get_auth
from app.modules.projects.services import create_project
from app.modules.projects.schemas import ProjectPrivacy, DifficultyLevel
# from app.responses.handler import create_response
# from app.responses.models import Response
# from typing import Optional
import json
from typing import Optional
from app.exceptions.models import CustomError
project_router = APIRouter()



@project_router.post("/create_project"
                    #  , response_model=Response[UserCreateResponse]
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
        category=category,
        supportEmail=supportEmail,
        privacy=privacy.value,
        difficultyLevel=difficultyLevel.value,
        points=points,
        keywords=keywords_list,
        notePinnedForModules=notePinnedForModules,
        photos=photos,
    )
    return result

    # result =  await create_project(db= db, )
    # return create_response(result=result, pydantic_model=UserCreateResponse, message="User has registered successfully")

