
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.modules.users.schemas import UserCreateRequest,  UserCreateResponse, UserLogInResponse, UserLoginRequest
from app.modules.users.services import create_user, login_user
from app.database import get_db 
from app.responses.handler import create_response
from app.responses.models import Response
user_router = APIRouter()



@user_router.post("/register-user", response_model=Response[UserCreateResponse])
async def register_user_(user:UserCreateRequest, db: AsyncSession = Depends(get_db)):
    result =  await create_user(db= db, phone= user.phone, name=user.name, password=user.password)
    return create_response(result=result, pydantic_model=UserCreateResponse, message="User has registered successfully")


@user_router.post("/login", response_model=Response[UserLogInResponse])
async def login_user_(
    body: UserLoginRequest,
    db: AsyncSession = Depends(get_db)
):
    result = await login_user(db=db, phoneOrUserName=body.phoneOrUserName, password=body.password)
    return create_response(result=result, pydantic_model=UserLogInResponse, message="Login successful")
