"""
Custom GraphQL endpoint that returns responses in exact REST API format
"""
import json
from typing import Any, Dict
from fastapi import Request, HTTPException, Depends
from fastapi.responses import JSONResponse
from app.graphqlSchema.schema import schema
from app.graphqlSchema.context import get_context
from app.database import get_db
from sqlalchemy.ext.asyncio import AsyncSession


async def execute_graphql_query(
    request: Request,
    query: str,
    variables: Dict[str, Any] = None,
    db: AsyncSession = None
) -> JSONResponse:
    """
    Execute GraphQL query and return response in REST API format
    """
    try:
        # Get context for GraphQL execution
        context = await get_context(request, db)
        
        # Execute GraphQL query
        result = await schema.execute(
            query,
            variable_values=variables or {},
            context_value=context
        )
        
        # Check for GraphQL errors
        if result.errors:
            # Return first error in REST API format
            error = result.errors[0]
            return JSONResponse(
                status_code=500,
                content={
                    "is_success": False,
                    "error": {
                        "message": str(error),
                        "resolution": "Please check your GraphQL query and try again"
                    }
                }
            )
        
        # Extract the actual response data
        if result.data:
            # Get the first (and should be only) field from the result
            operation_name = list(result.data.keys())[0]
            response_data = result.data[operation_name]

            print(f"Operation: {operation_name}")
            print(f"Response data: {response_data}")
            print(f"Response type: {type(response_data)}")

            # If the response is already in our format, return it directly
            if isinstance(response_data, dict) and "isSuccess" in response_data:
                # Convert isSuccess to is_success for consistency
                response_data["is_success"] = response_data.pop("isSuccess")

                # Determine status code based on success
                status_code = 200 if response_data.get("is_success", True) else 400
                return JSONResponse(
                    status_code=status_code,
                    content=response_data
                )

            # Handle Strawberry type objects
            if hasattr(response_data, '__dict__'):
                # Convert Strawberry object to dict
                response_dict = {}
                for key, value in response_data.__dict__.items():
                    if not key.startswith('_'):
                        response_dict[key] = value

                print(f"Converted dict: {response_dict}")

                if "is_success" in response_dict:
                    status_code = 200 if response_dict.get("is_success", True) else 400
                    return JSONResponse(
                        status_code=status_code,
                        content=response_dict
                    )
        
        # Fallback for unexpected response format
        return JSONResponse(
            status_code=500,
            content={
                "is_success": False,
                "error": {
                    "message": "Unexpected response format",
                    "resolution": "Please contact support"
                }
            }
        )
        
    except Exception as e:
        # Handle any unexpected errors
        return JSONResponse(
            status_code=500,
            content={
                "is_success": False,
                "error": {
                    "message": f"Internal server error: {str(e)}",
                    "resolution": "Please try again or contact support"
                }
            }
        )


async def custom_graphql_endpoint(request: Request, db: AsyncSession):
    """
    Custom GraphQL endpoint that returns responses in exact REST API format
    """
    try:
        # Parse request body
        body = await request.json()
        query = body.get("query")
        variables = body.get("variables", {})
        
        if not query:
            return JSONResponse(
                status_code=400,
                content={
                    "is_success": False,
                    "error": {
                        "message": "GraphQL query is required",
                        "resolution": "Please provide a valid GraphQL query"
                    }
                }
            )
        
        # Execute the GraphQL query
        return await execute_graphql_query(request, query, variables, db)
        
    except json.JSONDecodeError:
        return JSONResponse(
            status_code=400,
            content={
                "is_success": False,
                "error": {
                    "message": "Invalid JSON in request body",
                    "resolution": "Please provide valid JSON"
                }
            }
        )
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={
                "is_success": False,
                "error": {
                    "message": f"Request processing error: {str(e)}",
                    "resolution": "Please try again or contact support"
                }
            }
        )
