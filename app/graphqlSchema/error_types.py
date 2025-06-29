"""
GraphQL Error Types that match the existing REST API error structure
"""
import strawberry
from typing import Dict, Any
from app.exceptions.models import HubException, ExceptionContent


@strawberry.type
class GraphQLErrorDetail:
    """GraphQL error detail that matches REST API error structure"""
    message: str
    resolution: str


@strawberry.type
class GraphQLErrorResponse:
    """GraphQL error response that matches REST API structure"""
    is_success: bool = False
    error: GraphQLErrorDetail
    
    @classmethod
    def from_hub_exception(cls, exception: HubException):
        """Create GraphQL error response from HubException"""
        return cls(
            is_success=False,
            error=GraphQLErrorDetail(
                message=exception.message,
                resolution=exception.resolution or "No resolution provided"
            )
        )
    
    @classmethod
    def from_message(cls, message: str, resolution: str = "No resolution provided"):
        """Create GraphQL error response from message"""
        return cls(
            is_success=False,
            error=GraphQLErrorDetail(
                message=message,
                resolution=resolution
            )
        )


def create_graphql_error_dict(
    message: str, 
    status_code: int = 500, 
    resolution: str = "No resolution provided"
) -> Dict[str, Any]:
    """
    Create a GraphQL error dictionary that matches your REST API error structure
    """
    exception_content = ExceptionContent(message=message, resolution=resolution)
    
    return {
        "message": message,
        "extensions": {
            "code": status_code,
            "is_success": False,
            "error": exception_content.error,
            "resolution": resolution
        }
    }


def hub_exception_to_graphql_error(exception: HubException) -> Dict[str, Any]:
    """
    Convert HubException to GraphQL error format matching REST API structure
    """
    return create_graphql_error_dict(
        message=exception.message,
        status_code=exception.status_code,
        resolution=exception.resolution or "No resolution provided"
    )


# Custom GraphQL exceptions that can be raised in resolvers
class GraphQLCustomError(Exception):
    """
    Custom GraphQL error that matches your existing error structure
    """
    def __init__(self, message: str, status_code: int = 400, resolution: str = None):
        self.message = message
        self.status_code = status_code
        self.resolution = resolution or "No resolution provided"
        super().__init__(message)
    
    def to_graphql_error(self) -> Dict[str, Any]:
        """Convert to GraphQL error format"""
        return create_graphql_error_dict(
            message=self.message,
            status_code=self.status_code,
            resolution=self.resolution
        )


# Specific GraphQL error types for common scenarios
class GraphQLValidationError(GraphQLCustomError):
    """GraphQL validation error"""
    def __init__(self, message: str, resolution: str = "Please check your input and try again"):
        super().__init__(message, status_code=422, resolution=resolution)


class GraphQLAuthenticationError(GraphQLCustomError):
    """GraphQL authentication error"""
    def __init__(self, message: str = "Authentication required", resolution: str = "Please provide a valid access token"):
        super().__init__(message, status_code=401, resolution=resolution)


class GraphQLAuthorizationError(GraphQLCustomError):
    """GraphQL authorization error"""
    def __init__(self, message: str = "Access denied", resolution: str = "You don't have permission to access this resource"):
        super().__init__(message, status_code=403, resolution=resolution)


class GraphQLNotFoundError(GraphQLCustomError):
    """GraphQL not found error"""
    def __init__(self, message: str = "Resource not found", resolution: str = "Please check the resource ID and try again"):
        super().__init__(message, status_code=404, resolution=resolution)
