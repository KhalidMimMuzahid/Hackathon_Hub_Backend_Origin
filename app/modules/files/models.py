from sqlalchemy import Column, Integer, String, DateTime, BigInteger, Text, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base
from datetime import datetime
from enum import Enum


class FileTypeEnum(str, Enum):
    """Enum for file types"""
    IMAGE = "image"
    VIDEO = "video"
    DOCUMENT = "document"
    AUDIO = "audio"
    OTHER = "other"


class FileModel(Base):
    """Model for storing file metadata"""
    __tablename__ = 'files'

    id = Column(Integer, primary_key=True, index=True)
    original_filename = Column(String(255), nullable=False)
    stored_filename = Column(String(255), nullable=False, unique=True)
    file_path = Column(String(500), nullable=False)
    file_url = Column(String(500), nullable=False)
    file_type = Column(String(50), nullable=False)  # image, video, document, etc.
    mime_type = Column(String(100), nullable=False)  # image/jpeg, video/mp4, etc.
    file_size = Column(BigInteger, nullable=False)  # Size in bytes
    file_extension = Column(String(10), nullable=False)  # .jpg, .mp4, etc.

    # Optional: Link to user who uploaded the file
    uploaded_by = Column(Integer, ForeignKey('users.id'), nullable=True)

    # Metadata
    upload_date = Column(DateTime, default=datetime.utcnow, nullable=False)
    description = Column(Text, nullable=True)

    # Relationships
    uploader = relationship("User", back_populates="uploaded_files")