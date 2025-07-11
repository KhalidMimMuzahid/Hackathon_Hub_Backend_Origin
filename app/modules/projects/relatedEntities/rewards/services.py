from app.utils.query_builder import  query_builder
from fastapi import UploadFile
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.modules.files.services import upload_file
from typing import List, Optional
from enum import Enum

from app.modules.projects.models import Project
from app.exceptions.models import CustomError
from app.modules.projects.relatedEntities.rewards.schemas import RewardCreateRequest
from app.modules.projects.relatedEntities.rewards.models import Reward



async def create_reward(
    db: AsyncSession,
    user_id: int,
    body: RewardCreateRequest,
    photos: dict[str, UploadFile] = {},
):
    # Check if the project exists and the user has permission to create achievements
    query = select(Project.id).where((Project.id == body.projectId) & (Project.createdByUserId == user_id))
    result = await db.execute(query)
    existing_project = result.scalar_one_or_none()

    if not existing_project:
        raise CustomError(status_code=404, message="Project not found or you have no right to update it")

    # Prepare the data for the new reward
    reward_data = body.model_dump()
    # Convert enum fields to their string values
    if isinstance(reward_data.get("rewardFor"), Enum):
        reward_data["rewardFor"] = reward_data["rewardFor"].value



    photoUrl=None
    # Upload photo if provided
    if photos.get("thumbnailPhoto"):
        photo_file = photos.get("thumbnailPhoto")
        uploaded_file = await upload_file(db=db, file=photo_file)
        photoUrl = uploaded_file["url"]
    # Create the new reward instance
    new_reward = Reward(**reward_data, photoUrl=photoUrl)
    db.add(new_reward)
    await db.commit()
    await db.refresh(new_reward)

    if not new_reward:
        raise CustomError(status_code=401, message="Something Went Wrong")

    return new_reward



async def update_reward(
    db: AsyncSession,
    user_id: int,
    reward_id: int,
    body: RewardCreateRequest,
    photos: dict[str, UploadFile] = {},
):
    # Check if user owns the project
    query = select(Project.id).where((Project.id == body.projectId) & (Project.createdByUserId == user_id))
    resultForExistingProject = await db.execute(query)
    existingProject = resultForExistingProject.scalar_one_or_none()

    if not existingProject:
        raise CustomError(status_code=404, message="Project not found or you have no right to update it")

    # Check if reward exists
    query = select(Reward).where(Reward.id == reward_id)
    result = await db.execute(query)
    existing_reward = result.scalar_one_or_none()

    if not existing_reward:
        raise CustomError(status_code=404, message="Reward not found")

    # Update reward
    existing_reward.title = body.title
    existing_reward.description = body.description
    # Convert enum to string value for database
    existing_reward.rewardFor = body.rewardFor.value if hasattr(body.rewardFor, 'value') else body.rewardFor

    # Handle photo upload if provided
    if photos and "thumbnailPhoto" in photos:
        try:
            photo_file = photos.get("thumbnailPhoto")
            uploaded_file = await upload_file(db=db, file=photo_file)
            if uploaded_file and "url" in uploaded_file:
                existing_reward.photoUrl = uploaded_file["url"]
        except Exception as e:
            print(f"Error uploading reward photo: {e}")
            # Continue without updating photo if upload fails

    await db.commit()
    await db.refresh(existing_reward)

    return existing_reward


async def list_rewards(db: AsyncSession,page, limit, project_id: int):
    filters = {"projectId": project_id}  # Dynamic filters
    return await query_builder(db, Reward, filters, page, limit)
