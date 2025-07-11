from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import and_
from typing import Optional
from enum import Enum

from app.exceptions.models import CustomError
from app.modules.projects.models import Project
from app.modules.projects.relatedEntities.modules.models import Module
from app.modules.projects.relatedEntities.modules.relatedEntities.requirements.models import Requirement
from app.modules.projects.relatedEntities.modules.relatedEntities.requirements.schemas import RequirementCreateRequest, RequirementUpdateRequest
from app.utils.query_builder import query_builder


async def create_requirement(
    db: AsyncSession,
    user_id: int,
    body: RequirementCreateRequest,
):
    # Check if user owns the project through module
    query = select(Project.id).join(Module).where(
        and_(
            Module.id == body.moduleId,
            Project.createdByUserId == user_id
        )
    )
    resultForExistingProject = await db.execute(query)
    existingProject = resultForExistingProject.scalar_one_or_none()

    if not existingProject:
        raise CustomError(status_code=404, message="Module not found or you have no right to create requirements for it")

    # Check if requirement number already exists for this module
    query = select(Requirement.id).where(
        and_(
            Requirement.moduleId == body.moduleId,
            Requirement.requirement_no == body.requirement_no
        )
    )
    existing_requirement = await db.execute(query)
    if existing_requirement.scalar_one_or_none():
        raise CustomError(status_code=422, message=f"Requirement number {body.requirement_no} already exists for this module")

    # Prepare the data for the new requirement
    requirement_data = body.model_dump()
    # Convert enum fields to their string values
    if isinstance(requirement_data.get("type"), Enum):
        requirement_data["type"] = requirement_data["type"].value

    # Create the new requirement instance
    new_requirement = Requirement(**requirement_data)
    db.add(new_requirement)
    await db.commit()
    await db.refresh(new_requirement)

    if not new_requirement:
        raise CustomError(status_code=500, message="Failed to create requirement")

    return new_requirement


async def update_requirement(
    db: AsyncSession,
    user_id: int,
    requirement_id: int,
    body: RequirementUpdateRequest,
):
    # Get the requirement and check ownership through module and project
    query = select(Requirement).join(Module).join(Project).where(
        and_(
            Requirement.id == requirement_id,
            Project.createdByUserId == user_id
        )
    )
    result = await db.execute(query)
    existing_requirement = result.scalar_one_or_none()

    if not existing_requirement:
        raise CustomError(status_code=404, message="Requirement not found or you have no right to update it")

    # Check if requirement number conflicts (if being updated)
    if body.requirement_no is not None and body.requirement_no != existing_requirement.requirement_no:
        query = select(Requirement.id).where(
            and_(
                Requirement.moduleId == existing_requirement.moduleId,
                Requirement.requirement_no == body.requirement_no,
                Requirement.id != requirement_id
            )
        )
        conflicting_requirement = await db.execute(query)
        if conflicting_requirement.scalar_one_or_none():
            raise CustomError(status_code=422, message=f"Requirement number {body.requirement_no} already exists for this module")

    # Update requirement fields
    update_data = body.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        if value is not None:
            if field == "type" and hasattr(value, 'value'):
                # Convert enum to string value for database
                setattr(existing_requirement, field, value.value)
            else:
                setattr(existing_requirement, field, value)

    await db.commit()
    await db.refresh(existing_requirement)
    
    return existing_requirement


async def get_requirement(
    db: AsyncSession,
    requirement_id: int,
):
    query = select(Requirement).where(Requirement.id == requirement_id)
    result = await db.execute(query)
    requirement = result.scalar_one_or_none()
    
    if not requirement:
        raise CustomError(status_code=404, message="Requirement not found")
    
    return requirement


async def list_requirements(
    db: AsyncSession,
    module_id: int,
    page: int = 1,
    limit: int = 10,
):
    filters = {"moduleId": module_id}
    return await query_builder(db, Requirement, filters, page, limit, order_by="requirement_no")


async def delete_requirement(
    db: AsyncSession,
    user_id: int,
    requirement_id: int,
):
    # Get the requirement and check ownership through module and project
    query = select(Requirement).join(Module).join(Project).where(
        and_(
            Requirement.id == requirement_id,
            Project.createdByUserId == user_id
        )
    )
    result = await db.execute(query)
    existing_requirement = result.scalar_one_or_none()

    if not existing_requirement:
        raise CustomError(status_code=404, message="Requirement not found or you have no right to delete it")

    await db.delete(existing_requirement)
    await db.commit()
    
    return {"message": "Requirement deleted successfully"}
