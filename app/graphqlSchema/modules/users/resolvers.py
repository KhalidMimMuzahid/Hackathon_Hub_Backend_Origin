import strawberry
from sqlalchemy import select
from app.modules.users.models import User as UserModel
from app.graphqlSchema.modules.users.types import (
    UserType,
    SignUpInput,
    SignInInput,
    SignUpResponse,
    SignInResponse,
    ProfileResponse
)
from app.graphqlSchema.response_handler import (
    create_signup_response,
    create_signin_response,
    create_profile_response,
    create_error_response_for_signup,
    create_error_response_for_signin,
    create_error_response_for_profile
)
from app.modules.users.services import create_user, login_user
from app.exceptions.models import CustomError


def validate_signup_input(input: SignUpInput):
    """Validate signup input with same logic as REST API"""
    # Validate phone number
    if len(input.phone) != 14 or not input.phone.startswith("+880") or not input.phone[1:].isdigit():
        raise CustomError(
            status_code=422,
            message="Phone number must be exactly 14 digits and start with +880",
            resolution="Please provide a valid phone number in format +880XXXXXXXXXX"
        )

    # Validate name
    if len(input.name.strip()) < 2 or len(input.name.strip()) > 100:
        raise CustomError(
            status_code=422,
            message="Name must be between 2 and 100 characters",
            resolution="Please provide a name with 2-100 characters"
        )

    # Validate password
    if len(input.password.strip()) < 6:
        raise CustomError(
            status_code=422,
            message="Password must be at least 6 characters long",
            resolution="Please provide a password with at least 6 characters"
        )


def validate_signin_input(input: SignInInput):
    """Validate signin input with same logic as REST API"""
    # Validate phoneOrUserName
    if not input.phoneOrUserName or len(input.phoneOrUserName.strip()) < 4:
        raise CustomError(
            status_code=422,
            message="Phone or username is required",
            resolution="Please provide a valid phone number or username"
        )

    # Validate password
    if not input.password or len(input.password.strip()) < 6:
        raise CustomError(
            status_code=422,
            message="Password is required",
            resolution="Please provide a valid password"
        )


@strawberry.type
class UserMutation:
    @strawberry.mutation
    async def sign_up(self, input: SignUpInput, info) -> SignUpResponse:
        """
        Register a new user with the same validation logic as REST API
        """
        try:
            # Validate input
            validate_signup_input(input)

            # Get database session from context
            db = info.context["db"]

            # Use the same service function as REST API
            data = await create_user(
                db=db,
                phone=input.phone,
                name=input.name,
                password=input.password
            )

            # Return success response matching REST API structure
            return create_signup_response(
                user_data=data,
                message="User has registered successfully"
            )

        except CustomError as e:
            # Return error response in exact REST API format
            return create_error_response_for_signup(
                message=e.message,
                resolution=e.resolution or "No resolution provided"
            )
        except Exception as e:
            # Return error response for unexpected errors
            return create_error_response_for_signup(
                message=f"Registration failed: {str(e)}",
                resolution="Please try again or contact support"
            )

    @strawberry.mutation
    async def sign_in(self, input: SignInInput, info) -> SignInResponse:
        """
        Authenticate user with the same validation logic as REST API
        """
        try:
            # Validate input
            validate_signin_input(input)

            # Get database session from context
            db = info.context["db"]

            # Use the same service function as REST API
            data = await login_user(
                db=db,
                phoneOrUserName=input.phoneOrUserName,
                password=input.password
            )

            # Return success response matching REST API structure
            return create_signin_response(
                user_data=data,
                message="Login successful"
            )

        except CustomError as e:
            # Return error response in exact REST API format
            return create_error_response_for_signin(
                message=e.message,
                resolution=e.resolution or "No resolution provided"
            )
        except Exception as e:
            # Return error response for unexpected errors
            return create_error_response_for_signin(
                message=f"Login failed: {str(e)}",
                resolution="Please try again or contact support"
            )


@strawberry.type
class UserQuery:
    @strawberry.field
    async def user_profile(self, info, id: int) -> UserType:
        """
        Get user profile by ID (requires authentication)
        """
        db = info.context["db"]
        result = await db.execute(select(UserModel).where(UserModel.id == id))
        user = result.scalar_one_or_none()

        if not user:
            raise CustomError(
                status_code=404,
                message=f"User {id} not found",
                resolution="Please check the user ID and try again"
            )

        return UserType(
            id=user.id,
            userName=user.userName,
            name=user.name,
            photoUrl=user.photoUrl,
            role=user.role.value if user.role else None,  # Convert enum to string value
            points=user.points,
            rankLevel=user.rankLevel,
            access_token=""  # Don't return access token in profile queries
        )

    @strawberry.field
    async def me(self, info) -> ProfileResponse:
        """
        Get current authenticated user's profile (requires access token)
        """
        try:
            # Get user data from context (set by authentication middleware)
            user_data = info.context.get("user")
            if not user_data:
                return create_error_response_for_profile(
                    message="Authentication required",
                    resolution="Please provide a valid access token in Authorization header"
                )

            # Get database session from context
            db = info.context["db"]

            # Fetch user from database
            result = await db.execute(select(UserModel).where(UserModel.id == user_data["id"]))
            user = result.scalar_one_or_none()

            if not user:
                return create_error_response_for_profile(
                    message="User not found",
                    resolution="Your authentication token may be invalid or expired"
                )

            # Prepare user data for response
            user_profile_data = {
                "id": user.id,
                "userName": user.userName,
                "name": user.name,
                "photoUrl": user.photoUrl,
                "role": user.role.value if user.role else None,  # Convert enum to string value
                "points": user.points,
                "rankLevel": user.rankLevel
            }

            # Return success response matching REST API structure
            return create_profile_response(
                user_data=user_profile_data,
                message="Profile retrieved successfully"
            )

        except Exception as e:
            # Handle unexpected errors
            return create_error_response_for_profile(
                message=f"Failed to fetch profile: {str(e)}",
                resolution="Please try again or contact support"
            )

    @strawberry.field
    async def my_profile(self, info) -> ProfileResponse:
        """
        Get current authenticated user's profile (alias for 'me' query)
        """
        return await self.me(info)