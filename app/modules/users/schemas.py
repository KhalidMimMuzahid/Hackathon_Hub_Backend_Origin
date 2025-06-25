from pydantic import BaseModel, field_validator, Field
from exceptions.handler import CustomError
from enum import Enum

# Define an enumeration for Role
class UserRoleEnum(str, Enum):
    admin = "admin"
    user = "user"

class UserCreateRequest(BaseModel):
    phone :str
    name :str
    password :str

    @field_validator("password")
    @classmethod
    def validate_password(cls, value):
        if len(value) < 6 or len(value) > 12:
            raise CustomError(status_code=422, message="Password length must be between 6 to 12")
        return value



class UserCreateResponse(BaseModel):
    # id: int
    # phone :str
    name :str
    role : UserRoleEnum
    access_token:str
    # password :str
    class Config:
        orm_mode = True
        extra = "ignore"  # This will ignore any extra fields (like "password")


class UserLogInResponse(BaseModel):
    # id: int
    # phone :str
    name :str
    role : UserRoleEnum
    access_token:str
    photoUrl:str
    class Config:
        orm_mode = True
        extra = "ignore"
