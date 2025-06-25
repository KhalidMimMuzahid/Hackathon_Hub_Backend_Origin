from sqlalchemy import Column, Integer, String, Boolean, Enum
from database import Base
import enum


# # contactInfo:
# # badges
# # skilss: string[]
# # interests: string[]
# # challengesWorkingOn: id[] (id of challenge)
# challengesSolved: id[] (id of challenge)



# Define an enumeration for role type
class UserRoleEnum(enum.Enum):
    admin = "admin"
    user =  "user"

# Define an enumeration for role type
class profilePrivacyEnum(enum.Enum):
    public = "public"
    inOnchain =  "inOnchain"

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    userName = Column(String, unique=True, index=True)
    phone = Column(String, unique=True, index=True)
    role = Column(Enum(UserRoleEnum), nullable=False, default= "user")
    profilePrivacy = Column(Enum(profilePrivacyEnum), nullable=False, default= "public")
    level = Column(Integer,  unique=False, default=1) # level or rank
    points  = Column(Integer,  unique=False, default=0) # level or rank
    photoUrl = Column(String,  unique=False)
    name = Column(String,  unique=False, index=True)
    description= Column(String,  unique=False, index=False)
    isVerified = Column(Boolean,  unique=False, default=False)
    isBanned = Column(Boolean,  unique=False, default=False)
    password = Column(String, nullable=False)