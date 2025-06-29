"""
GraphQL Error Handler for Custom Exceptions
Matches the existing error structure from app/exceptions/
"""
import strawberry
from strawberry.types import ExecutionResult
from typing import Any, Dict, List
from app.exceptions.models import CustomError, HubException, ExceptionContent
from sqlalchemy.exc import SQLAlchemyError
import re


def format_hub_exception(error: HubException) -> Dict[str, Any]:
    """Format HubException (CustomError) for GraphQL response matching REST API structure exactly"""
    # Create ExceptionContent to match REST API error format exactly
    exception_content = ExceptionContent(
        message=error.message,
        resolution=error.resolution or "No resolution provided"
    )

    # Return exact format as REST API
    return exception_content.to_dict()


def format_sqlalchemy_error(error: SQLAlchemyError) -> Dict[str, Any]:
    """Format SQLAlchemyError for GraphQL response matching REST API structure exactly"""
    message = error.args[0] if error.args else "something went wrong"

    # Extract DETAIL from PostgreSQL error messages (same logic as REST handler)
    if "DETAIL:" in message:
        match = re.search(r"DETAIL: (.*)", message)
        if match:
            message = match.group(1).strip()

    # Create ExceptionContent to match REST API format exactly
    exception_content = ExceptionContent(
        message=message,
        resolution="No resolution provided"
    )

    # Return exact format as REST API
    return exception_content.to_dict()


def format_validation_error(_: Exception) -> Dict[str, Any]:
    """Format validation errors for GraphQL response matching REST API structure exactly"""
    # Create ExceptionContent to match REST API format exactly
    exception_content = ExceptionContent(
        message="Try to make definition of this error",
        resolution="No resolution provided"
    )

    # Return exact format as REST API
    return exception_content.to_dict()


def format_generic_error(_: Exception) -> Dict[str, Any]:
    """Format generic errors for GraphQL response matching REST API structure exactly"""
    # Create ExceptionContent to match REST API format exactly
    exception_content = ExceptionContent(
        message="Internal server error",
        resolution="No resolution provided"
    )

    # Return exact format as REST API
    return exception_content.to_dict()


def custom_error_handler(errors: List[Exception], result: ExecutionResult) -> ExecutionResult:
    """
    Custom error handler for GraphQL that matches the existing REST API error structure exactly
    Handles multiple errors as a single error with the exact format as REST API
    """
    if not errors:
        return result

    # Take the first error (handle multiple errors as single error)
    first_error = errors[0]

    # Determine the error format based on error type
    if isinstance(first_error, (CustomError, HubException)):
        error_response = format_hub_exception(first_error)
    elif hasattr(first_error, 'original_error') and isinstance(first_error.original_error, (CustomError, HubException)):
        error_response = format_hub_exception(first_error.original_error)
    elif isinstance(first_error, SQLAlchemyError):
        error_response = format_sqlalchemy_error(first_error)
    elif hasattr(first_error, 'original_error') and isinstance(first_error.original_error, SQLAlchemyError):
        error_response = format_sqlalchemy_error(first_error.original_error)
    elif "validation" in str(first_error).lower():
        error_response = format_validation_error(first_error)
    else:
        error_response = format_generic_error(first_error)

    # Set the result data to the error response (matching REST API exactly)
    result.data = error_response
    result.errors = None  # Remove GraphQL errors, use data instead

    return result


# GraphQL-specific error types that match your REST API structure
@strawberry.type
class GraphQLError:
    """GraphQL error type that matches REST API error structure"""
    is_success: bool = False
    error: Dict[str, str]


@strawberry.type
class GraphQLErrorResponse:
    """GraphQL error response that matches REST API structure"""
    is_success: bool = False
    error: Dict[str, str]

    @classmethod
    def from_exception(cls, exception: HubException):
        """Create GraphQL error response from HubException"""
        exception_content = ExceptionContent(
            message=exception.message,
            resolution=exception.resolution or "No resolution provided"
        )
        return cls(
            is_success=False,
            error=exception_content.error
        )
