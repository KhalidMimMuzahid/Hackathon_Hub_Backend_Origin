# from enum import Enum
# from typing import List, Dict, Union


# # Define an enumeration for Role
# class UserRoleEnum(str, Enum):
#     admin = "admin"
#     super_admin = "super_admin"

# # Define the authentication dictionary type
# TAuth = Dict[str, Union[str, UserRoleEnum]]




from enum import Enum
from typing import TypedDict


# Define an enumeration for user roles
class UserRoleEnum(str, Enum):
    admin = "admin"
    user = "user"
    moderator = "moderator"

# Define a strict dictionary type using TypedDict
class TAuth(TypedDict):
    phone: str
    id: str
    role: UserRoleEnum





