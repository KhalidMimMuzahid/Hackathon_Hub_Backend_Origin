from sqlalchemy import Column, Integer, String, Boolean, Text, Enum
from sqlalchemy.orm import relationship
from app.database import Base
import enum

class UserRole(enum.Enum):
    admin = "admin"
    user = "user"
    moderator = "moderator"

class ProfilePrivacy(enum.Enum):
    public = "public"
    loggedin_user = "loggedin-user"


class User(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True, index=True)
    userName = Column(String(50), unique=True, nullable=False)
    phone = Column(String(20), unique=True, nullable=False)
    passwordHash = Column(String(128), nullable=False)
    phoneVerified = Column(Boolean, default=False)
    isBanned = Column(Boolean, default=False)
    name = Column(String(25), nullable=False)
    contactInfo = Column(Text, nullable=True)
    photoUrl = Column(String(255), nullable=True)
    role = Column(Enum(UserRole), default=UserRole.user, nullable=False)
    profilePrivacy = Column(Enum(ProfilePrivacy), default=ProfilePrivacy.public, nullable=False)
    bio = Column(Text, nullable=True)
    rankLevel = Column(Integer, default=1)
    points = Column(Integer, default=0)


    # Reverse Relation
    # userSkills
    # userBadges
    # userInterests
    uploaded_files = relationship("FileModel", back_populates="uploader")

    def __repr__(self):
        return f"<User id={self.id} userName={self.userName} points={self.points}>"
