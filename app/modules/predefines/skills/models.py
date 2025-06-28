from app.database import Base
from sqlalchemy import Column, Integer, String, Text, ForeignKey
class PredefinedSkill(Base):
    __tablename__ = 'predefinedSkills'
    id = Column(Integer, primary_key=True)
    category= Column(String(50), nullable=False)
    title = Column(String(50), nullable=False)
    createdByUser = Column(Integer, ForeignKey('users.id'), nullable=False)
