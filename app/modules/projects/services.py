
from fastapi import UploadFile
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.modules.files.services import upload_file
from typing import List, Optional
from app.modules.projects.models import Project
from app.modules.predefines.projectCategories.models import PredefinedProjectCategory
from app.exceptions.models import CustomError


async def create_project(
    db: AsyncSession,
    user_id: str,
    title: str,
    description: str,
    category: str,
    supportEmail: str,
    privacy: str,
    difficultyLevel: str,
    points: int,
    keywords: Optional[List[str]],
    notePinnedForModules: Optional[str],
    photos: dict[str, UploadFile] = {},
):
    photoUrl=None
    # Upload photo if provided
    if photos.get("thumbnailPhoto"):
        photo_file = photos.get("thumbnailPhoto")
        uploaded_file = await upload_file(db=db, file=photo_file)
        photoUrl = uploaded_file["url"]

    query = select(PredefinedProjectCategory).where(PredefinedProjectCategory.title == category)
    result = await db.execute(query)
    predefinedCategory = result.scalar_one_or_none()

    if not predefinedCategory:
        raise CustomError(status_code=422, message="Project category is not from the list")

    new_project = Project(
        createdByUserId =  int(user_id),
        title=title,
        description=description,
        category=category,
        supportEmail=supportEmail,
        privacy=privacy,
        difficultyLevel=difficultyLevel,
        points=points,
        keywords=keywords,
        photoUrl=photoUrl,
        notePinnedForModules=notePinnedForModules
    )

    db.add(new_project)
    await db.commit()
    await db.refresh(new_project)

    return new_project


async def update_project(
    db: AsyncSession,
    project_id: int,
    user_id: str,
    title: str,
    description: str,
    category: str,
    supportEmail: str,
    privacy: str,
    difficultyLevel: str,
    points: int,
    keywords: Optional[List[str]],
    notePinnedForModules: Optional[str],
    photos: dict[str, UploadFile] = {},
):
    

    query = select(Project).where((Project.id == project_id) & (Project.createdByUserId == int(user_id)))
    result = await db.execute(query)
    existingProject = result.scalar_one_or_none()

    if not existingProject:
        raise CustomError(status_code=404, message="Project not found or you have no right to update it")


    # Upload photo if provided
    if photos.get("thumbnailPhoto"):
        photo_file = photos.get("thumbnailPhoto")
        uploaded_file = await upload_file(db=db, file=photo_file)
        existingProject.photoUrl = uploaded_file["url"]

    if title:
        existingProject.title = title
    if description:
        existingProject.description = description
    if category:
        query = select(PredefinedProjectCategory).where(PredefinedProjectCategory.title == category)
        result = await db.execute(query)
        predefinedCategory = result.scalar_one_or_none()
        if not predefinedCategory:
            raise CustomError(status_code=422, message="Project category is not from the list")
        existingProject.category = category
        
    if supportEmail:
        existingProject.supportEmail = supportEmail
    if privacy:
        existingProject.privacy = privacy
    if difficultyLevel:
        existingProject.difficultyLevel = difficultyLevel
    if points:
        existingProject.points = points
    if keywords:
        for keyword in keywords:
            if keyword not in existingProject.keywords:
                existingProject.keywords.append(keyword)
    if notePinnedForModules:
        existingProject.notePinnedForModules = notePinnedForModules

    await db.commit()
    await db.refresh(existingProject)
    return existingProject


async def get_project(
    db: AsyncSession,
    project_id: int,
):
    query = select(Project).where(Project.id == project_id)
    result = await db.execute(query)
    project = result.scalar_one_or_none()

    if not project:
        raise CustomError(status_code=404, message="Project not found")

    return project
