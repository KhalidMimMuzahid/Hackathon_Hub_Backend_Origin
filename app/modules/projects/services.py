
from fastapi import UploadFile
from sqlalchemy.ext.asyncio import AsyncSession
# from app.modules.users.utils import make_html_body
from app.modules.files.services import upload_file
from typing import List, Optional
from app.modules.projects.models import Project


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