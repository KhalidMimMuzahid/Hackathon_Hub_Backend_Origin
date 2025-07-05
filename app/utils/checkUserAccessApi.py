from typing import Union, List
from app.common.types import TAuth, UserRoleEnum
from app.exceptions.models import CustomError


def check_user_access_api(auth: TAuth, access_users: Union[List[UserRoleEnum], str]):
    if access_users == "all":
        return  # ✅ Everyone is allowed

    if auth["role"] in access_users:
        return  # ✅ Role is allowed

    # ❌ Access denied
    raise CustomError(
        message="You have no right to access this API",
        status_code=400
    )