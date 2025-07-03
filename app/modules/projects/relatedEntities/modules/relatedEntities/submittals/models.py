import uuid
from sqlalchemy import Column, String, Integer, Enum, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.database import Base
import enum

class SubmittalType(enum.Enum):
    text = "text"
    link = "link"
    file = "file"

class Submittal(Base):
    __tablename__ = "submittals"

    id = Column(Integer, primary_key=True, index=True)
    moduleId = Column(Integer, ForeignKey("modules.id", ondelete="CASCADE"), nullable=False)

    requirement_no = Column(Integer, nullable=False)
    title = Column(String, nullable=False)
    type = Column(Enum(SubmittalType), nullable=False)

    text = Column(String, nullable=True)
    link = Column(String, nullable=True)
    file = Column(String, nullable=True)

    # Relationship (optional, if needed in queries)
    module = relationship("Module", back_populates="submittals")
