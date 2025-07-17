from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, Enum
from sqlalchemy.orm import relationship
from app.database import Base
from sqlalchemy.sql import func
import enum

class UserRole(enum.Enum):
    admin = "admin"
    user = "user"
    moderator = "moderator"

class ProfilePrivacy(enum.Enum):
    public = "public"
    private = "private"


class User(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True, index=True)
    userName = Column(String(20), unique=True, nullable=False) #editable by the user
    phone = Column(String(20), unique=True, nullable=False)
    passwordHash = Column(String(128), nullable=False)
    phoneVerified = Column(Boolean, default=False)
    isBanned = Column(Boolean, default=False)
    name = Column(String(25), nullable=False) #editable by the user
    contactInfo = Column(Text, nullable=True) #editable by the user
    photoUrl = Column(String(255), nullable=True) #editable by the user
    role = Column(Enum(UserRole), default=UserRole.user, nullable=False)
    profilePrivacy = Column(Enum(ProfilePrivacy), default=ProfilePrivacy.public, nullable=False) #editable by the user
    bio = Column(Text, nullable=True) #editable by the user
    rankLevel = Column(Integer, default=1)
    points = Column(Integer, default=0)


    # Reverse Relation
    projects = relationship("Project", back_populates="createdBy", cascade="all, delete")

    # Point transaction relationships
    pointTransactionsReceived = relationship("PointTransaction", foreign_keys="PointTransaction.solverUserId", back_populates="solver")
    pointTransactionsAwarded = relationship("PointTransaction", foreign_keys="PointTransaction.judgeUserId", back_populates="judge")

    # userSkills
    # userBadges
    # userInterests
    createdAt = Column(DateTime(timezone=True), server_default=func.now())
    updatedAt = Column(DateTime(timezone=True), onupdate=func.now())


    def __repr__(self):
        return f"<User id={self.id} userName={self.userName} points={self.points}>"
