
import uuid
from sqlalchemy import Column, Integer, DateTime, LargeBinary, String
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import UUID  # Use PostgreSQL UUID type

from app.database import Base


class File(Base):
    __tablename__ = "files"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, unique=True, index=True) 
    file_type= Column(String,  nullable=False )
    file = Column(LargeBinary, nullable=True)  # Store binary image as BLOB
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())



# class FileModel(Base):
#     __tablename__ = 'files_blob'
#     id = Column(Integer, primary_key=True, index=True)
#     filename = Column(String(255), nullable=False)
#     content_type = Column(String(100), nullable=False)
#     data = Column(LargeBinary, nullable=False)
#     uploaded_by = Column(Integer, ForeignKey('users.id'), nullable=True)

#     uploader = relationship("User")