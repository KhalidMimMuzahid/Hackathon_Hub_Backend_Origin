
from fastapi import APIRouter
# from sqlalchemy.ext.asyncio import AsyncSession
# from app.modules.users.schemas import (UserCreateRequest, UserCreateResponse,
#     UserLoggedInStatusResponse, UserLoginRequest, UserLogInResponse, ChangeUsernameRequest, ChangeUsernameResponse, ProfileUpdateRequest, UserProfileUpdateResponse)
# from app.modules.users.services import create_user, login_user, check_logged_in_status_service, change_username, update_user_profile
# from app.database import get_db 
# from app.responses.handler import create_response
# from app.responses.models import Response
# from typing import Optional
project_router = APIRouter()



@project_router.post("/create_project"
                    #  , response_model=Response[UserCreateResponse]
                     )
async def register_user_(user:UserCreateRequest, db: AsyncSession = Depends(get_db)):
    result =  await create_user(db= db, phone= user.phone, name=user.name, password=user.password)
    return create_response(result=result, pydantic_model=UserCreateResponse, message="User has registered successfully")

