from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base  # Assuming you have a shared Base in app/database.py

class Arrangement(Base):
    __tablename__ = "arrangements"

    id = Column(Integer, primary_key=True, index=True)
    projectId = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), unique=True, nullable=False)
    eventStartsOn = Column(DateTime, nullable=False)
    eventEndsOn = Column(DateTime, nullable=False)
    eventLocation = Column(String(255), nullable=False)
    latitude = Column(Integer, nullable=True)
    longitude = Column(Integer, nullable=True)

    publishedOn = Column(DateTime, server_default=func.now())
    expiredOn = Column(DateTime, nullable=True)

    # Optional: Relationship with Project
    project = relationship("Project", back_populates="arrangement")

    createdAt = Column(DateTime(timezone=True), server_default=func.now())
    updatedAt = Column(DateTime(timezone=True), onupdate=func.now())

    def __repr__(self):
        return f"<Arrangement id={self.id} project={self.project} location={self.eventLocation}>"
