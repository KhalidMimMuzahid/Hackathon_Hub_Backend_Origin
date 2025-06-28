
import strawberry
from enum import Enum

@strawberry.enum
class UserRoleEnum(Enum):
    admin = "admin"
    user = "user"
    moderator = "moderator"

@strawberry.type
class UserType:
    id: int
    userName: str
    phone: str
    name: str
    photoUrl: str | None
    role: UserRoleEnum
    points: int
    rankLevel: int

@strawberry.input
class SignUpInput:
    phone: str
    name: str
    password: str

@strawberry.input
class SignInInput:
    phoneOrUserName: str
    password: str