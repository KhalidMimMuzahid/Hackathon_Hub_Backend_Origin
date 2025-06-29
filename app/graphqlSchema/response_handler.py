"""
GraphQL Response Handler matching REST API structure exactly
"""
from typing import Type, Union, List, Optional, Any
from app.graphqlSchema.modules.users.types import (
    ErrorDetail, 
    MetaData,
    UserData,
    UserProfileData,
    UserLoginData,
    SignUpResponse,
    SignInResponse,
    ProfileResponse
)
from app.exceptions.models import CustomError


def create_graphql_error_response(
    message: str, 
    resolution: str = "No resolution provided"
) -> dict:
    """
    Create GraphQL error response matching REST API error structure exactly
    """
    return {
        "is_success": False,
        "error": ErrorDetail(
            message=message,
            resolution=resolution
        )
    }


def create_graphql_success_response(
    message: str,
    data: Any,
    meta_data: Optional[MetaData] = None
) -> dict:
    """
    Create GraphQL success response matching REST API structure exactly
    """
    return {
        "is_success": True,
        "message": message,
        "data": data,
        "meta_data": meta_data
    }


def create_signup_response(
    user_data: dict,
    message: str = "User has registered successfully"
) -> SignUpResponse:
    """
    Create signup response matching REST API structure
    """
    try:
        data = UserData(
            id=user_data["id"],
            userName=user_data["userName"],
            name=user_data["name"],
            photoUrl=user_data.get("photoUrl"),
            role=user_data["role"],
            points=user_data["points"],
            rankLevel=user_data["rankLevel"],
            access_token=user_data["access_token"]
        )
        
        return SignUpResponse(
            is_success=True,
            message=message,
            data=data,
            meta_data=None
        )
    except Exception as e:
        return SignUpResponse(
            is_success=False,
            error=ErrorDetail(
                message=f"Failed to create response: {str(e)}",
                resolution="Please try again or contact support"
            )
        )


def create_signin_response(
    user_data: dict,
    message: str = "Login successful"
) -> SignInResponse:
    """
    Create signin response matching REST API structure
    """
    try:
        data = UserLoginData(
            id=user_data["id"],
            name=user_data["name"],
            role=user_data["role"],
            photoUrl=user_data.get("photoUrl"),
            access_token=user_data["access_token"]
        )
        
        return SignInResponse(
            is_success=True,
            message=message,
            data=data,
            meta_data=None
        )
    except Exception as e:
        return SignInResponse(
            is_success=False,
            error=ErrorDetail(
                message=f"Failed to create response: {str(e)}",
                resolution="Please try again or contact support"
            )
        )


def create_profile_response(
    user_data: dict,
    message: str = "Profile retrieved successfully"
) -> ProfileResponse:
    """
    Create profile response matching REST API structure
    """
    try:
        data = UserProfileData(
            id=user_data["id"],
            userName=user_data["userName"],
            name=user_data["name"],
            photoUrl=user_data.get("photoUrl"),
            role=user_data["role"],
            points=user_data["points"],
            rankLevel=user_data["rankLevel"]
        )
        
        return ProfileResponse(
            is_success=True,
            message=message,
            data=data,
            meta_data=None
        )
    except Exception as e:
        return ProfileResponse(
            is_success=False,
            error=ErrorDetail(
                message=f"Failed to create response: {str(e)}",
                resolution="Please try again or contact support"
            )
        )


def create_error_response_for_signup(
    message: str,
    resolution: str = "No resolution provided"
) -> SignUpResponse:
    """Create error response for signup"""
    return SignUpResponse(
        is_success=False,
        error=ErrorDetail(message=message, resolution=resolution)
    )


def create_error_response_for_signin(
    message: str,
    resolution: str = "No resolution provided"
) -> SignInResponse:
    """Create error response for signin"""
    return SignInResponse(
        is_success=False,
        error=ErrorDetail(message=message, resolution=resolution)
    )


def create_error_response_for_profile(
    message: str,
    resolution: str = "No resolution provided"
) -> ProfileResponse:
    """Create error response for profile"""
    return ProfileResponse(
        is_success=False,
        error=ErrorDetail(message=message, resolution=resolution)
    )
