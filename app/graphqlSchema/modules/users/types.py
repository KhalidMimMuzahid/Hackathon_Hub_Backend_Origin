
import strawberry
from enum import Enum
from typing import Optional

@strawberry.enum
class UserRoleEnum(Enum):
    admin = "admin"
    user = "user"
    moderator = "moderator"

@strawberry.type
class UserType:
    id: int
    userName: str
    name: str
    photoUrl: Optional[str] = None
    role: UserRoleEnum
    points: int
    rankLevel: int
    access_token: str

@strawberry.type
class ErrorDetail:
    """Error detail matching REST API structure exactly"""
    message: str
    resolution: str

@strawberry.type
class MetaData:
    """Metadata for pagination matching REST API structure"""
    prev: Optional[int] = None
    next: Optional[int] = None
    current: int
    total: int

@strawberry.type
class ErrorResponse:
    """Error response matching REST API structure exactly"""
    is_success: bool = False
    error: ErrorDetail

@strawberry.type
class UserData:
    """User data structure matching REST API"""
    id: int
    userName: str
    name: str
    photoUrl: Optional[str] = None
    role: UserRoleEnum
    points: int
    rankLevel: int
    access_token: str

@strawberry.type
class UserProfileData:
    """User profile data structure matching REST API"""
    id: int
    userName: str
    name: str
    photoUrl: Optional[str] = None
    role: UserRoleEnum
    points: int
    rankLevel: int

@strawberry.type
class UserLoginData:
    """User login data structure matching REST API"""
    id: int
    name: str
    role: UserRoleEnum
    photoUrl: Optional[str] = None
    access_token: str

@strawberry.type
class SignUpResponse:
    """Response type for user registration matching REST API structure exactly"""
    is_success: bool = True
    message: Optional[str] = None
    data: Optional[UserData] = None
    meta_data: Optional[MetaData] = None
    # Error fields (only present when is_success = False)
    error: Optional[ErrorDetail] = None

@strawberry.type
class SignInResponse:
    """Response type for user login matching REST API structure exactly"""
    is_success: bool = True
    message: Optional[str] = None
    data: Optional[UserLoginData] = None
    meta_data: Optional[MetaData] = None
    # Error fields (only present when is_success = False)
    error: Optional[ErrorDetail] = None

@strawberry.type
class ProfileResponse:
    """Response type for user profile matching REST API structure exactly"""
    is_success: bool = True
    message: Optional[str] = None
    data: Optional[UserProfileData] = None
    meta_data: Optional[MetaData] = None
    # Error fields (only present when is_success = False)
    error: Optional[ErrorDetail] = None

@strawberry.input
class SignUpInput:
    phone: str
    name: str
    password: str

@strawberry.input
class SignInInput:
    phoneOrUserName: str
    password: str