from pydantic import BaseModel, field_validator, Field, model_validator
from app.exceptions.handler import CustomError
from enum import Enum
import re
# Define an enumeration for Role
class UserRoleEnum(str, Enum):
    admin = "admin"
    user = "user"
    moderator = "moderator"

class ProfilePrivacyEnum(str, Enum):
    public = "public"
    private = "private"

class UserCreateRequest(BaseModel):
    phone :str
    name :str
    password :str

    @field_validator("password")
    @classmethod
    def validate_password(cls, value):
        if len(value) < 8 or len(value) > 12:
            raise CustomError(status_code=422, message="Password must be 8–12 characters long")
        if not re.search(r"[A-Z]", value):
            raise CustomError(status_code=422, message="Password must contain at least one uppercase letter")
        if not re.search(r"[a-z]", value):
            raise CustomError(status_code=422, message="Password must contain at least one lowercase letter")
        if not re.search(r"[0-9]", value):
            raise CustomError(status_code=422, message="Password must contain at least one digit")
        if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", value):
            raise CustomError(status_code=422, message="Password must contain at least one special character")
        return value

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, value):
        if len(value) != 14 or not value.startswith("+880") or not value[1:].isdigit():
            raise CustomError(status_code=422, message="Phone number must be exactly 14 digits and start with +880")
        return value


    @field_validator("name")
    @classmethod
    def validate_name(cls, value):
        if len(value.strip()) < 2 or len(value.strip()) > 100:
            raise CustomError(status_code=422, message="Name must be between 2 and 100 characters")
        return value




class UserCreateResponse(BaseModel):
    id: int
    userName: str
    name :str
    photoUrl: str | None = None
    role : UserRoleEnum
    points: int
    rankLevel: int
    access_token:str
    class Config:
        orm_mode = True
        extra = "ignore"  # This will ignore any extra fields (like "password")


class UserLoginRequest(BaseModel):
    phoneOrUserName: str
    password: str


    @model_validator(mode="before")
    @classmethod
    def validate_required_fields(cls, values):
        if "phoneOrUserName" not in values or not str(values.get("phoneOrUserName", "")).strip():
            raise CustomError(status_code=422, message="phoneOrUserName field is required")

        if "password" not in values or not str(values.get("password", "")).strip():
            raise CustomError(status_code=422, message="password field is required")
        return values
    
    @field_validator("phoneOrUserName")
    @classmethod
    def validate_identifier(cls, value):
        if not value or len(value.strip()) < 4:
            raise CustomError(status_code=422, message="Phone or username is required")
        return value

    @field_validator("password")
    @classmethod
    def validate_password(cls, value):
        if not value or len(value.strip()) < 6:
            raise CustomError(status_code=422, message="Password is required")
        return value
    
class UserLogInResponse(BaseModel):
    id: int
    # userName: str
    # phone: str
    name: str
    role: UserRoleEnum
    photoUrl: str | None = None
    access_token: str

    class Config:
        orm_mode = True
        extra = "ignore"






class UserLoggedInStatusResponse(BaseModel):
    id: int
    userName: str
    name :str
    photoUrl: str | None = None
    role : UserRoleEnum
    points: int
    rankLevel: int
    access_token:str
    class Config:
        orm_mode = True
        extra = "ignore"  # This will ignore any extra fields (like "password")


class ChangeUsernameRequest(BaseModel):
    username :str

    @model_validator(mode="before")
    @classmethod
    def validate_required_fields(cls, values):
        if "username" not in values or not str(values.get("username", "")).strip():
            raise CustomError(status_code=422, message="username field is required")
        return values
    @field_validator("username")
    @classmethod
    def validate_username(cls, value):
        if len(value) < 5 or len(value) > 20:
            raise CustomError(status_code=422, message="Username must be 5–20 characters long")
        if not value.isalnum():
            raise CustomError(status_code=422, message="Username can only contain alphanumeric characters (letters and numbers)")
        return value
    

class ChangeUsernameResponse(BaseModel):
    id: int
    userName: str
    class Config:
        orm_mode = True
        extra = "ignore"  # This will ignore any extra fields (like "password")


class ProfileUpdateRequest(BaseModel):
    pass


class UserProfileUpdateResponse(BaseModel):
    id: int
    # userName: str
    contactInfo :str
    photoUrl: str | None = None
    bio : str
    profilePrivacy: ProfilePrivacyEnum
    class Config:
        orm_mode = True
        extra = "ignore"  # This will ignore any extra fields (like "password")


class GetMyProfileResponse(BaseModel):
    """Comprehensive profile response with all user fields"""
    id: int
    userName: str
    phone: str
    name: str
    contactInfo: str | None = None
    photoUrl: str | None = None
    role: UserRoleEnum
    profilePrivacy: ProfilePrivacyEnum
    bio: str | None = None
    rankLevel: int
    points: int
    phoneVerified: bool
    isBanned: bool
    createdAt: str | None = None
    updatedAt: str | None = None
    access_token: str

    class Config:
        orm_mode = True
        extra = "ignore"


class UsernameAvailabilityResponse(BaseModel):
    """Response for username availability check"""
    available: bool
    message: str

    class Config:
        orm_mode = True


class UserSearchResponse(BaseModel):
    """Response for user search results"""
    id: int
    name: str
    userName: str
    email: str | None = None
    photoUrl: str | None = None

    class Config:
        orm_mode = True
