# from fastapi import Request, HTTPException, Security, Depends
# from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
# from typing import Dict, Any
# from pydantic import BaseModel
# import os
# from app.utils.manage_auth import decode_access_token
# from app.exceptions.models import CustomError
# from urllib.parse import urlparse

# # Define security scheme
# security = HTTPBearer(auto_error=False)

# # Define excluded routes that don't require authentication
# PUBLIC_ROUTES = {
#     "/api/v1/users/register-user",
#     "/api/v1/users/login",
#     "/api/v1/files/get",
#     "/api/v1/files"
# }

# # GraphQL routes that don't require authentication
# GRAPHQL_PUBLIC_OPERATIONS = {
#     "signUp",
#     "signIn"
# }

# # Define the user payload structure
# class TokenData(BaseModel):
#     phone: str
#     id: str
#     role: str

# async def authenticate_user(
#     request: Request, credentials: HTTPAuthorizationCredentials = Security(security)
# ):
#     """Middleware-style function for authenticating users before hitting the router."""
#     path = urlparse(request.url.path).path  # Extract path without query parameters
#     print("path: ", path)

#     # Skip authentication for public routes
#     if path in PUBLIC_ROUTES:
#         return

#     # For GraphQL, handle authentication differently
#     if path == "/graphql" or path == "/api/v1/graphql":
#         # Extract JWT from the Authorization header (optional for GraphQL)
#         token = credentials.credentials if credentials else None
#         if token:
#             try:
#                 # Decode and validate the token
#                 token_data = decode_access_token(token)
#                 auth = token_data["auth"]
#                 if auth and all(k in auth for k in ["phone", "id", "role"]):
#                     # Attach user data to the request for GraphQL resolvers
#                     request.state.user = auth
#             except CustomError:
#                 # For GraphQL, don't raise error here, let resolvers handle it
#                 pass
#         return

#     # For REST API routes, require authentication
#     # Extract JWT from the Authorization header
#     token = credentials.credentials if credentials else None
#     if not token:
#         raise CustomError(message= "access_token is required", status_code=403, resolution="please provide a token")

#     # Decode and validate the token
#     token_data = decode_access_token(token)

#     auth=token_data["auth"]
#     if not auth:
#         raise CustomError(message= "no enough data has provided in this token", status_code=401)
#     # Validate required claims
#     if not all(k in auth for k in ["phone", "id", "role"]):
#         raise CustomError(message= "no enough data has provided in this token", status_code=401)

#     # Attach user data to the request for further use
#     request.state.user = auth











from fastapi import Request, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import cast

from urllib.parse import urlparse
from app.utils.manage_auth import decode_access_token
from app.exceptions.models import CustomError

from app.common.types import TAuth, UserRoleEnum  # Adjust path to where you store TAuth/UserRoleEnum

# Define security scheme
security = HTTPBearer(auto_error=False)

# Define public routes
PUBLIC_ROUTES = {
    "/api/v1/users/register-user",
    "/api/v1/users/login",
    "/api/v1/users/search",
    "/api/v1/files/get",
    "/api/v1/files",
    "/api/v1/leaderboard/",
    "/api/v1/leaderboard/statistics",
    "/api/v1/leaderboard/test"
}

GRAPHQL_PUBLIC_OPERATIONS = {
    "signUp",
    "signIn"
}

async def authenticate_user(
    request: Request, credentials: HTTPAuthorizationCredentials = Security(security)
):
    path = urlparse(request.url.path).path

    if path in PUBLIC_ROUTES:
        return

    token = credentials.credentials if credentials else None

    if path in ["/graphql", "/api/v1/graphql"]:
        if token:
            try:
                token_data = decode_access_token(token)
                auth_data = token_data.get("auth", {})

                if not all(k in auth_data for k in ("phone", "id", "role")):
                    return  # Let GraphQL resolver handle it

                # Cast to strict TAuth
                auth: TAuth = cast(TAuth, auth_data)

                # Optional: Strict role check
                if auth["role"] not in UserRoleEnum.__members__.values():
                    return

                request.state.user = auth
            except CustomError:
                pass
        return

    # REST route requires auth
    if not token:
        raise CustomError(
            message="access_token is required",
            status_code=403,
            resolution="please provide a token"
        )

    try:
        token_data = decode_access_token(token)
    except CustomError as e:
        raise e

    auth_data = token_data.get("auth")

    if not auth_data or not all(k in auth_data for k in ("phone", "id", "role")):
        raise CustomError(
            message="no enough data has provided in this token",
            status_code=401
        )

    # Cast safely to TAuth
    try:
        auth: TAuth = {
            "phone": str(auth_data["phone"]),
            "id": str(auth_data["id"]),
            "role": UserRoleEnum(auth_data["role"])
        }
    except (ValueError, TypeError):
        raise CustomError(
            message="invalid token payload structure",
            status_code=401
        )

    # Attach to request
    request.state.user = auth
