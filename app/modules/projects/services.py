
from fastapi import UploadFile
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from sqlalchemy import func, and_, or_
from app.modules.files.services import upload_file
from typing import List, Optional, Dict, Any
from app.modules.projects.models import Project
from app.modules.predefines.projectCategories.models import PredefinedProjectCategory
from app.modules.submissions.submissionForProject.models import SubmissionForProject
from app.exceptions.models import CustomError
import math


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
    title: Optional[str] = None,
    description: Optional[str] = None,
    category: Optional[str] = None,
    supportEmail: Optional[str] = None,
    privacy: Optional[str] = None,
    difficultyLevel: Optional[str] = None,
    points: Optional[int] = None,
    keywords: Optional[List[str]] = None,
    notePinnedForModules: Optional[str] = None,
    photos: dict[str, UploadFile] = {},
):
    

    query = select(Project).where((Project.id == project_id) & (Project.createdByUserId == int(user_id)))
    result = await db.execute(query)
    existingProject = result.scalar_one_or_none()

    if not existingProject:
        raise CustomError(status_code=404, message="Project not found or you have no right to update it")

    # Validate points if being updated
    if points is not None:
        # Import here to avoid circular imports
        from app.modules.projects.relatedEntities.modules.services import calculate_project_point_allocation

        # Get current module allocation
        point_allocation = await calculate_project_point_allocation(db, project_id)
        allocated_points = point_allocation['allocated_points']

        if points < allocated_points:
            raise CustomError(
                status_code=422,
                message=f"Project points ({points}) cannot be less than allocated module points ({allocated_points}). Please increase project points or reduce module points first."
            )


    # Upload photo if provided
    if photos and photos.get("thumbnailPhoto"):
        try:
            photo_file = photos.get("thumbnailPhoto")
            uploaded_file = await upload_file(db=db, file=photo_file)
            if uploaded_file and "url" in uploaded_file:
                existingProject.photoUrl = uploaded_file["url"]
        except Exception as e:
            print(f"Error uploading file: {e}")
            # Continue without updating photo if upload fails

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
    if keywords is not None:
        # Replace existing keywords with new ones
        existingProject.keywords = keywords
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

async def get_projects_list(
    db: AsyncSession,
    user_id: int,
    category: Optional[str] = None,
    privacy: Optional[str] = None,
    difficulty_level: Optional[str] = None,
    created_by_user_id: Optional[int] = None,
    keyword: Optional[str] = None,
    page: int = 1,
    limit: int = 10
) -> Dict[str, Any]:
    """
    Get paginated list of projects with optional filtering
    """
    # Base query
    query = select(Project).options(selectinload(Project.modules))

    # Apply filters
    filters = []

    if category:
        filters.append(Project.category == category)

    if privacy:
        filters.append(Project.privacy == privacy)

    if difficulty_level:
        filters.append(Project.difficultyLevel == difficulty_level)

    if created_by_user_id:
        filters.append(Project.createdByUserId == created_by_user_id)

    if keyword:
        # Search in title, description, and keywords
        keyword_filter = or_(
            Project.title.ilike(f"%{keyword}%"),
            Project.description.ilike(f"%{keyword}%"),
            Project.keywords.any(keyword.lower())
        )
        filters.append(keyword_filter)

    if filters:
        query = query.where(and_(*filters))

    # Get total count
    count_query = select(func.count(Project.id))
    if filters:
        count_query = count_query.where(and_(*filters))

    total_result = await db.execute(count_query)
    total = total_result.scalar()

    # Apply pagination
    offset = (page - 1) * limit
    query = query.offset(offset).limit(limit).order_by(Project.createdAt.desc())

    # Execute query
    result = await db.execute(query)
    projects = result.scalars().all()

    # Get user's started projects
    started_projects_query = select(SubmissionForProject.project).where(
        SubmissionForProject.user == user_id
    )
    started_result = await db.execute(started_projects_query)
    started_project_ids = set(started_result.scalars().all())

    # Prepare response data
    project_list = []
    for project in projects:
        project_data = {
            "id": project.id,
            "title": project.title,
            "description": project.description,
            "photoUrl": project.photoUrl,
            "category": project.category,
            "privacy": project.privacy.value,
            "difficultyLevel": project.difficultyLevel.value,
            "points": project.points,
            "keywords": project.keywords,
            "createdByUserId": project.createdByUserId,
            "createdAt": project.createdAt,
            "moduleCount": len(project.modules) if project.modules else 0,
            "isStarted": project.id in started_project_ids,
            "canStart": project.createdByUserId != user_id  # Can't start own project
        }
        project_list.append(project_data)

    total_pages = math.ceil(total / limit)

    return {
        "projects": project_list,
        "total": total,
        "page": page,
        "limit": limit,
        "totalPages": total_pages
    }
