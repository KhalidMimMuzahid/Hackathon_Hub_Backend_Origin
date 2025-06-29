from strawberry.types import Info
from strawberry.permission import BasePermission
from typing import Any

class IsAuthenticated(BasePermission):
    message = "Authentication required"

    def has_permission(self, _: Any, info: Info, **kwargs) -> bool:
        return bool(info.context.get("user"))