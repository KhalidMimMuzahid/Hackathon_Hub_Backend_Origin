
from fastapi import APIRouter, Depends, Request, Form, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from app.modules.users.schemas import (UserCreateRequest, UserCreateResponse,
    UserLoggedInStatusResponse, UserLoginRequest, UserLogInResponse, ChangeUsernameRequest, ChangeUsernameResponse, ProfileUpdateRequest, UserProfileUpdateResponse, GetMyProfileResponse, UsernameAvailabilityResponse, UserSearchResponse)
from app.modules.users.services import create_user, login_user, check_logged_in_status_service, change_username, update_user_profile, get_my_profile_service, check_username_availability, search_users
from app.database import get_db 
from app.responses.handler import create_response
from app.responses.models import Response
from typing import Optional 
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




@user_router.get("/check_logged_in_status", response_model=Response[UserLoggedInStatusResponse]
)
async def check_logged_in_status(request: Request, db: AsyncSession = Depends(get_db)):
    auth=request.state.user
    result= await check_logged_in_status_service(db, auth)
    return create_response(result=result, pydantic_model=UserLoggedInStatusResponse, message="User authenticate successfully")


@user_router.get("/profile", response_model=Response[GetMyProfileResponse])
async def get_user_profile(request: Request, db: AsyncSession = Depends(get_db)):
    """Get current user's comprehensive profile information"""
    auth = request.state.user
    result = await get_my_profile_service(db, auth)
    return create_response(result=result, pydantic_model=GetMyProfileResponse, message="Profile retrieved successfully")


@user_router.get("/check-username-availability", response_model=Response[UsernameAvailabilityResponse])
async def check_username_availability_(
    username: str,
    request: Request,
    db: AsyncSession = Depends(get_db)
):
    """Check if a username is available"""
    auth = request.state.user
    result = await check_username_availability(db=db, username=username, auth=auth)
    return create_response(result=result, pydantic_model=UsernameAvailabilityResponse, message="Username availability checked")


@user_router.put("/change_username", response_model=Response[ChangeUsernameResponse])
async def change_username_(
    request: Request,
    body: ChangeUsernameRequest,
    db: AsyncSession = Depends(get_db)
):
    auth=request.state.user
    result = await change_username(db=db, username=body.username, auth=auth)
    return create_response(result=result, pydantic_model=ChangeUsernameResponse, message="username has changed successfully")


@user_router.put("/update_user_profile"
                    # , response_model=Response[UserProfileUpdateResponse]
                    )
async def update_user_profile_(
    request: Request,
    name: Optional[str] = Form(None),
    contactInfo: Optional[str] = Form(None),
    profilePhoto: Optional[UploadFile] = File(None),
    profilePrivacy: Optional[str] = Form(None),
    bio: Optional[str] = Form(None),
    db: AsyncSession = Depends(get_db),
):
    photos={
        "profilePhoto": profilePhoto,
    }
    auth=request.state.user
    # Remove None values before passing to service
    photos = {key: file for key, file in photos.items() if file is not None}
    result = await update_user_profile(
        db=db,
        name=name,
        contactInfo=contactInfo,
        profilePrivacy=profilePrivacy,
        bio=bio,
        photos=photos,
        auth=auth
    )
    return result
    # return create_response(result=result, pydantic_model=UserProfileUpdateResponse, message="profile updated successfully")


@user_router.get("/search", response_model=Response[list[UserSearchResponse]])
async def search_users_endpoint(
    query: str,
    limit: int = 10,
    db: AsyncSession = Depends(get_db)
):
    """Search for users by name, username, or email"""
    result = await search_users(db=db, query=query, limit=limit)
    return create_response(result=result, pydantic_model=list[UserSearchResponse], message="Users found successfully")
