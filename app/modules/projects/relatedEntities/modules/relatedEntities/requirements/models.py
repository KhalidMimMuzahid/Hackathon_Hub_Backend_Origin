import uuid
from sqlalchemy import Column, String, Integer, Enum, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.database import Base
import enum

class RequirementType(enum.Enum):
    text = "text"
    link = "link"
    file = "file"

class Requirement(Base):
    __tablename__ = "requirements"
    id = Column(Integer, primary_key=True, index=True)
    moduleId = Column(Integer, ForeignKey("modules.id", ondelete="CASCADE"), nullable=False)

    requirement_no = Column(Integer, nullable=False)
    title = Column(String, nullable=False)
    
    type = Column(Enum(RequirementType), nullable=False)

    text = Column(String, nullable=True)
    link = Column(String, nullable=True)
    file = Column(String, nullable=True)

    # Optional relationship to Module
    module = relationship("Module", back_populates="requirements")
