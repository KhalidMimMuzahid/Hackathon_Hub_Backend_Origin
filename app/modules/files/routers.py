from fastapi import APIRouter, Depends, UploadFile, File, Form, Request, Query
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from app.modules.files.schemas import FileUploadResponse, FileInfoResponse, FileListResponse
from app.modules.files.services import (
    upload_file,
    get_file_by_id,
    get_files_by_user,
    get_all_files
)
from app.database import get_db
from app.responses.handler import create_response
from app.responses.models import Response
from app.exceptions.models import CustomError
import os

file_router = APIRouter()


@file_router.post("/upload", response_model=Response[FileUploadResponse])
async def upload_file_endpoint(
    request: Request,
    file: UploadFile = File(...),
    description: Optional[str] = Form(None),
    db: AsyncSession = Depends(get_db)
):
    """
    Upload a file

    - **file**: The file to upload (images, videos, documents, audio)
    - **description**: Optional description for the file

    Returns file information including the URL to access the file
    """
    # Get user from request (if authenticated)
    user_id = None
    if hasattr(request.state, 'user') and request.state.user:
        user_id = request.state.user.get('id')

    # Get base URL for file URLs
    base_url = f"{request.url.scheme}://{request.url.netloc}"

    # Upload file
    result = await upload_file(
        db=db,
        file=file,
        base_url=base_url,
        user_id=user_id,
        description=description
    )

    return create_response(
        result=result,
        pydantic_model=FileUploadResponse,
        message="File uploaded successfully"
    )


@file_router.get("/info/{file_id}", response_model=Response[FileInfoResponse])
async def get_file_info(
    file_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Get file information by ID
    """
    result = await get_file_by_id(db=db, file_id=file_id)

    if not result:
        raise CustomError(
            status_code=404,
            message="File not found",
            resolution="Please check the file ID and try again"
        )

    return create_response(
        result=result,
        pydantic_model=FileInfoResponse,
        message="File information retrieved successfully"
    )


@file_router.get("/list", response_model=Response[FileListResponse])
async def list_files(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    file_type: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    """
    Get list of all files with pagination

    - **skip**: Number of files to skip (for pagination)
    - **limit**: Maximum number of files to return
    - **file_type**: Filter by file type (image, video, document, audio, other)
    """
    result = await get_all_files(
        db=db,
        skip=skip,
        limit=limit,
        file_type=file_type
    )

    return create_response(
        result=result,
        pydantic_model=FileListResponse,
        message="Files retrieved successfully"
    )


@file_router.get("/my-files", response_model=Response[FileListResponse])
async def get_my_files(
    request: Request,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: AsyncSession = Depends(get_db)
):
    """
    Get files uploaded by the current user (requires authentication)

    - **skip**: Number of files to skip (for pagination)
    - **limit**: Maximum number of files to return
    """
    # Check if user is authenticated
    if not hasattr(request.state, 'user') or not request.state.user:
        raise CustomError(
            status_code=401,
            message="Authentication required",
            resolution="Please provide a valid access token"
        )

    user_id = request.state.user.get('id')

    result = await get_files_by_user(
        db=db,
        user_id=user_id,
        skip=skip,
        limit=limit
    )

    return create_response(
        result=result,
        pydantic_model=FileListResponse,
        message="Your files retrieved successfully"
    )


# Static file serving endpoint
@file_router.get("/{folder}/{filename}")
async def serve_file(folder: str, filename: str):
    """
    Serve uploaded files

    This endpoint serves the actual file content for viewing in browser or Next.js app
    """
    file_path = os.path.join("uploads", folder, filename)

    # Check if file exists
    if not os.path.exists(file_path):
        raise CustomError(
            status_code=404,
            message="File not found",
            resolution="Please check the file URL and try again"
        )

    # Return file response
    return FileResponse(
        path=file_path,
        filename=filename,
        media_type='application/octet-stream'
    )