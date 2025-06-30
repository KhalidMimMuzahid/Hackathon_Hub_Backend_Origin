from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum


class FileTypeEnum(str, Enum):
    """Enum for file types"""
    IMAGE = "image"
    VIDEO = "video"
    DOCUMENT = "document"
    AUDIO = "audio"
    OTHER = "other"


class FileUploadResponse(BaseModel):
    """Response schema for file upload"""
    id: int
    original_filename: str
    stored_filename: str
    file_url: str
    file_type: str
    mime_type: str
    file_size: int
    file_extension: str
    upload_date: datetime
    description: Optional[str] = None
    uploaded_by: Optional[int] = None
    
    class Config:
        orm_mode = True
        extra = "ignore"


class FileInfoResponse(BaseModel):
    """Response schema for file information"""
    id: int
    original_filename: str
    file_url: str
    file_type: str
    mime_type: str
    file_size: int
    file_extension: str
    upload_date: datetime
    description: Optional[str] = None
    
    class Config:
        orm_mode = True
        extra = "ignore"


class FileListResponse(BaseModel):
    """Response schema for file list"""
    files: list[FileInfoResponse]
    total_count: int
    
    class Config:
        orm_mode = True


# File upload configuration
class FileUploadConfig:
    """Configuration for file uploads"""
    
    # Maximum file size (50MB)
    MAX_FILE_SIZE = 50 * 1024 * 1024
    
    # Allowed file types and their MIME types
    ALLOWED_FILE_TYPES = {
        # Images
        "image/jpeg": {"extension": ".jpg", "type": "image", "folder": "images"},
        "image/jpg": {"extension": ".jpg", "type": "image", "folder": "images"},
        "image/png": {"extension": ".png", "type": "image", "folder": "images"},
        "image/gif": {"extension": ".gif", "type": "image", "folder": "images"},
        "image/webp": {"extension": ".webp", "type": "image", "folder": "images"},
        "image/svg+xml": {"extension": ".svg", "type": "image", "folder": "images"},
        
        # Videos
        "video/mp4": {"extension": ".mp4", "type": "video", "folder": "videos"},
        "video/avi": {"extension": ".avi", "type": "video", "folder": "videos"},
        "video/mov": {"extension": ".mov", "type": "video", "folder": "videos"},
        "video/wmv": {"extension": ".wmv", "type": "video", "folder": "videos"},
        "video/webm": {"extension": ".webm", "type": "video", "folder": "videos"},
        
        # Documents
        "application/pdf": {"extension": ".pdf", "type": "document", "folder": "documents"},
        "application/msword": {"extension": ".doc", "type": "document", "folder": "documents"},
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document": {"extension": ".docx", "type": "document", "folder": "documents"},
        "application/vnd.ms-excel": {"extension": ".xls", "type": "document", "folder": "documents"},
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": {"extension": ".xlsx", "type": "document", "folder": "documents"},
        "application/vnd.ms-powerpoint": {"extension": ".ppt", "type": "document", "folder": "documents"},
        "application/vnd.openxmlformats-officedocument.presentationml.presentation": {"extension": ".pptx", "type": "document", "folder": "documents"},
        "text/plain": {"extension": ".txt", "type": "document", "folder": "documents"},
        "text/csv": {"extension": ".csv", "type": "document", "folder": "documents"},
        
        # Audio
        "audio/mpeg": {"extension": ".mp3", "type": "audio", "folder": "audio"},
        "audio/wav": {"extension": ".wav", "type": "audio", "folder": "audio"},
        "audio/ogg": {"extension": ".ogg", "type": "audio", "folder": "audio"},
        "audio/mp4": {"extension": ".m4a", "type": "audio", "folder": "audio"},
    }
    
    # Upload directory
    UPLOAD_DIR = "uploads"
    
    @classmethod
    def is_allowed_file_type(cls, mime_type: str) -> bool:
        """Check if file type is allowed"""
        return mime_type in cls.ALLOWED_FILE_TYPES
    
    @classmethod
    def get_file_info(cls, mime_type: str) -> dict:
        """Get file information by MIME type"""
        return cls.ALLOWED_FILE_TYPES.get(mime_type, {
            "extension": ".unknown",
            "type": "other",
            "folder": "others"
        })
