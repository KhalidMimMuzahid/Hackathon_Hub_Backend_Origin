from strawberry.types import Info
import strawberry

class IsAuthenticated:
    message = "Authentication required"

    def has_permission(self, source, info: Info, **kwargs) -> bool:
        return bool(info.context.get("user"))