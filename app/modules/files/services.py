import os
import uuid
import shutil
from typing import Optional, List
from fastapi import UploadFile, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.modules.files.models import FileModel
from app.modules.files.schemas import FileUploadConfig
from app.exceptions.models import CustomError
from app.utils.model_to_dict import model_to_dict


async def validate_file(file: UploadFile) -> dict:
    """
    Validate uploaded file
    Returns file information if valid, raises CustomError if invalid
    """
    # Check if file exists
    if not file.filename:
        raise CustomError(
            status_code=400,
            message="No file provided",
            resolution="Please select a file to upload"
        )

    # Read file content to check size and type
    content = await file.read()
    file_size = len(content)

    # Reset file pointer
    await file.seek(0)

    # Check file size
    if file_size > FileUploadConfig.MAX_FILE_SIZE:
        max_size_mb = FileUploadConfig.MAX_FILE_SIZE / (1024 * 1024)
        raise CustomError(
            status_code=413,
            message=f"File too large. Maximum size is {max_size_mb}MB",
            resolution=f"Please upload a file smaller than {max_size_mb}MB"
        )

    # Check file type
    mime_type = file.content_type
    if not FileUploadConfig.is_allowed_file_type(mime_type):
        allowed_types = list(FileUploadConfig.ALLOWED_FILE_TYPES.keys())
        raise CustomError(
            status_code=415,
            message=f"File type '{mime_type}' not supported",
            resolution=f"Allowed file types: {', '.join(allowed_types[:10])}..."
        )

    # Get file information
    file_info = FileUploadConfig.get_file_info(mime_type)

    return {
        "content": content,
        "size": file_size,
        "mime_type": mime_type,
        "file_info": file_info,
        "original_filename": file.filename
    }


async def save_file_to_disk(file_data: dict, base_url: str) -> dict:
    """
    Save file to disk and return file information
    """
    # Generate unique filename
    file_extension = file_data["file_info"]["extension"]
    unique_filename = f"{uuid.uuid4()}{file_extension}"

    # Create folder path
    folder = file_data["file_info"]["folder"]
    folder_path = os.path.join(FileUploadConfig.UPLOAD_DIR, folder)

    # Create directory if it doesn't exist
    os.makedirs(folder_path, exist_ok=True)

    # Full file path
    file_path = os.path.join(folder_path, unique_filename)

    # Save file
    with open(file_path, "wb") as f:
        f.write(file_data["content"])

    # Generate file URL
    file_url = f"{base_url}/files/{folder}/{unique_filename}"

    return {
        "stored_filename": unique_filename,
        "file_path": file_path,
        "file_url": file_url
    }


async def upload_file(
    db: AsyncSession,
    file: UploadFile,
    base_url: str,
    user_id: Optional[int] = None,
    description: Optional[str] = None
) -> dict:
    """
    Upload file and save metadata to database
    """
    try:
        # Validate file
        file_data = await validate_file(file)

        # Save file to disk
        file_info = await save_file_to_disk(file_data, base_url)

        # Create database record
        file_record = FileModel(
            original_filename=file_data["original_filename"],
            stored_filename=file_info["stored_filename"],
            file_path=file_info["file_path"],
            file_url=file_info["file_url"],
            file_type=file_data["file_info"]["type"],
            mime_type=file_data["mime_type"],
            file_size=file_data["size"],
            file_extension=file_data["file_info"]["extension"],
            uploaded_by=user_id,
            description=description
        )

        db.add(file_record)
        await db.commit()
        await db.refresh(file_record)

        # Convert to dict and return
        result = model_to_dict(file_record)
        return result

    except CustomError:
        # Re-raise custom errors
        raise
    except Exception as e:
        # Handle unexpected errors
        raise CustomError(
            status_code=500,
            message=f"File upload failed: {str(e)}",
            resolution="Please try again or contact support"
        )


async def get_file_by_id(db: AsyncSession, file_id: int) -> Optional[dict]:
    """
    Get file information by ID
    """
    result = await db.execute(select(FileModel).where(FileModel.id == file_id))
    file_record = result.scalar_one_or_none()

    if not file_record:
        return None

    return model_to_dict(file_record)


async def get_files_by_user(
    db: AsyncSession,
    user_id: int,
    skip: int = 0,
    limit: int = 100
) -> dict:
    """
    Get files uploaded by a specific user
    """
    # Get total count
    count_result = await db.execute(
        select(FileModel).where(FileModel.uploaded_by == user_id)
    )
    total_count = len(count_result.scalars().all())

    # Get files with pagination
    result = await db.execute(
        select(FileModel)
        .where(FileModel.uploaded_by == user_id)
        .offset(skip)
        .limit(limit)
        .order_by(FileModel.upload_date.desc())
    )
    files = result.scalars().all()

    return {
        "files": [model_to_dict(file) for file in files],
        "total_count": total_count
    }


async def get_all_files(
    db: AsyncSession,
    skip: int = 0,
    limit: int = 100,
    file_type: Optional[str] = None
) -> dict:
    """
    Get all files with optional filtering by type
    """
    # Build query
    query = select(FileModel)

    if file_type:
        query = query.where(FileModel.file_type == file_type)

    # Get total count
    count_result = await db.execute(query)
    total_count = len(count_result.scalars().all())

    # Get files with pagination
    result = await db.execute(
        query.offset(skip).limit(limit).order_by(FileModel.upload_date.desc())
    )
    files = result.scalars().all()

    return {
        "files": [model_to_dict(file) for file in files],
        "total_count": total_count
    }