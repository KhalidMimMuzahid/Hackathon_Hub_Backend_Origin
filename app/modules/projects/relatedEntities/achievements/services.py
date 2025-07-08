from app.utils.query_builder import  query_builder
from fastapi import UploadFile
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.modules.files.services import upload_file
from typing import List, Optional
from enum import Enum
from app.modules.projects.relatedEntities.achievements.schemas import AchievementCreateRequest
from app.modules.projects.models import Project
from app.exceptions.models import CustomError
from app.modules.projects.relatedEntities.achievements.models import Achievement


async def create_achievement(
    db: AsyncSession,
    user_id: int,
    body: AchievementCreateRequest,
    photos: dict[str, UploadFile] = {},
):
    # Check if the project exists and the user has permission to create achievements
    query = select(Project.id).where((Project.id == body.projectId) & (Project.createdByUserId == user_id))
    result = await db.execute(query)
    existing_project = result.scalar_one_or_none()

    if not existing_project:
        raise CustomError(status_code=404, message="Project not found or you have no right to update it")

    # Prepare the data for the new achievement
    achievement_data = body.model_dump()
    # Convert enum fields to their string values
    if isinstance(achievement_data.get("rule"), Enum):
        achievement_data["rule"] = achievement_data["rule"].value
    if isinstance(achievement_data.get("achievementFor"), Enum):
        achievement_data["achievementFor"] = achievement_data["achievementFor"].value

    #validate the rule
    rule = achievement_data.get("rule")
    if not isinstance(rule, str):
        raise CustomError(status_code=422, message=f"Invalid rule value: {rule}. Must be a string.")


    # Check if the rule is valid then check for related fields
    if rule == "r_01_min___point_on_whole_project":
        if achievement_data.get("r_01_minPoint") is None:
            raise CustomError(status_code=422, message="r_01_minPoint field is required for this rule")
        achievement_data["r_02_totalModuleCompletion"] = None  # Ensure this field is not set for this rule
        achievement_data["r_04_firstNthPlayer"] = None
    elif rule == "r_02_min___module_completion":
        if achievement_data.get("r_02_totalModuleCompletion") is None:
            raise CustomError(status_code=422, message="r_02_totalModuleCompletion field is required for this rule")
        achievement_data["r_01_minPoint"] = None  # Ensure this field is not set for this rule
        achievement_data["r_04_firstNthPlayer"] = None
    elif rule == "r_04_be_one_of_the_first___players_on_the_project":
        if achievement_data.get("r_04_firstNthPlayer") is None:
            raise CustomError(status_code=422, message="r_04_firstNthPlayer field is required for this rule")
        achievement_data["r_01_minPoint"] = None  # Ensure this field is not set for this rule
        achievement_data["r_02_totalModuleCompletion"] = None
    
    # if any rule is related to any DB field, then check if the field is present 

    
    photoUrl=None
    # Upload photo if provided
    if photos.get("thumbnailPhoto"):
        photo_file = photos.get("thumbnailPhoto")
        uploaded_file = await upload_file(db=db, file=photo_file)
        photoUrl = uploaded_file["url"]
    # Create the new achievement instance
    new_achievement = Achievement(**achievement_data, photoUrl=photoUrl)
    db.add(new_achievement)
    await db.commit()
    await db.refresh(new_achievement)

    if not new_achievement:
        raise CustomError(status_code=401, message="Something Went Wrong")

    return new_achievement


async def list_achievements(db: AsyncSession,page, limit, project_id: int):
    filters = {"projectId": project_id}  # Dynamic filters
    return await query_builder(db, Achievement, filters, page, limit)
