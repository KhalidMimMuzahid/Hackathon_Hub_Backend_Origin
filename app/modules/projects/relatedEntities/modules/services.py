from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import and_
from typing import Optional
from fastapi import UploadFile
from enum import Enum

from app.exceptions.models import CustomError
from app.modules.projects.models import Project
from app.modules.projects.relatedEntities.modules.models import Module
from app.modules.projects.relatedEntities.modules.schemas import ModuleCreateRequest, ModuleUpdateRequest
from app.modules.files.services import upload_file
from app.utils.query_builder import query_builder


async def create_module(
    db: AsyncSession,
    user_id: int,
    body: ModuleCreateRequest,
    photos: dict = None,
):
    # Check if user owns the project
    query = select(Project.id).where((Project.id == body.projectId) & (Project.createdByUserId == user_id))
    resultForExistingProject = await db.execute(query)
    existingProject = resultForExistingProject.scalar_one_or_none()

    if not existingProject:
        raise CustomError(status_code=404, message="Project not found or you have no right to create modules for it")

    # Check if module number already exists for this project
    query = select(Module.id).where((Module.projectId == body.projectId) & (Module.module_no == body.module_no))
    existing_module = await db.execute(query)
    if existing_module.scalar_one_or_none():
        raise CustomError(status_code=422, message=f"Module number {body.module_no} already exists for this project")

    # Prepare the data for the new module
    module_data = body.model_dump()
    # Convert enum fields to their string values
    if isinstance(module_data.get("category"), Enum):
        module_data["category"] = module_data["category"].value

    photo_url = None
    # Upload photo if provided
    if photos and photos.get("thumbnailPhoto"):
        try:
            photo_file = photos.get("thumbnailPhoto")
            uploaded_file = await upload_file(db=db, file=photo_file)
            if uploaded_file and "url" in uploaded_file:
                photo_url = uploaded_file["url"]
        except Exception as e:
            print(f"Error uploading module photo: {e}")
            # Continue without photo if upload fails

    # Create the new module instance
    new_module = Module(**module_data, photo_url=photo_url)
    db.add(new_module)
    await db.commit()
    await db.refresh(new_module)

    if not new_module:
        raise CustomError(status_code=500, message="Failed to create module")

    return new_module


async def update_module(
    db: AsyncSession,
    user_id: int,
    module_id: int,
    body: ModuleUpdateRequest,
    photos: dict = None,
):
    # Get the module and check ownership
    query = select(Module).join(Project).where(
        and_(
            Module.id == module_id,
            Project.createdByUserId == user_id
        )
    )
    result = await db.execute(query)
    existing_module = result.scalar_one_or_none()

    if not existing_module:
        raise CustomError(status_code=404, message="Module not found or you have no right to update it")

    # Check if module number conflicts (if being updated)
    if body.module_no is not None and body.module_no != existing_module.module_no:
        query = select(Module.id).where(
            and_(
                Module.projectId == existing_module.projectId,
                Module.module_no == body.module_no,
                Module.id != module_id
            )
        )
        conflicting_module = await db.execute(query)
        if conflicting_module.scalar_one_or_none():
            raise CustomError(status_code=422, message=f"Module number {body.module_no} already exists for this project")

    # Update module fields
    update_data = body.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        if value is not None:
            if field == "category" and hasattr(value, 'value'):
                # Convert enum to string value for database
                setattr(existing_module, field, value.value)
            else:
                setattr(existing_module, field, value)

    # Handle photo upload if provided
    if photos and photos.get("thumbnailPhoto"):
        try:
            photo_file = photos.get("thumbnailPhoto")
            uploaded_file = await upload_file(db=db, file=photo_file)
            if uploaded_file and "url" in uploaded_file:
                existing_module.photo_url = uploaded_file["url"]
        except Exception as e:
            print(f"Error uploading module photo: {e}")
            # Continue without updating photo if upload fails

    await db.commit()
    await db.refresh(existing_module)
    
    return existing_module


async def get_module(
    db: AsyncSession,
    module_id: int,
):
    query = select(Module).where(Module.id == module_id)
    result = await db.execute(query)
    module = result.scalar_one_or_none()
    
    if not module:
        raise CustomError(status_code=404, message="Module not found")
    
    return module


async def list_modules(
    db: AsyncSession,
    project_id: int,
    page: int = 1,
    limit: int = 10,
):
    filters = {"projectId": project_id}
    return await query_builder(db, Module, filters, page, limit, order_by="module_no")


async def delete_module(
    db: AsyncSession,
    user_id: int,
    module_id: int,
):
    # Get the module and check ownership
    query = select(Module).join(Project).where(
        and_(
            Module.id == module_id,
            Project.createdByUserId == user_id
        )
    )
    result = await db.execute(query)
    existing_module = result.scalar_one_or_none()

    if not existing_module:
        raise CustomError(status_code=404, message="Module not found or you have no right to delete it")

    await db.delete(existing_module)
    await db.commit()
    
    return {"message": "Module deleted successfully"}
