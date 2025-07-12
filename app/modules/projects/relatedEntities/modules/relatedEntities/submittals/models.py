import uuid
import enum
from sqlalchemy import Column, String, Integer, ForeignKey, Enum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.database import Base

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



    # Relationship (optional, if needed in queries)
    module = relationship("Module", back_populates="submittals")
