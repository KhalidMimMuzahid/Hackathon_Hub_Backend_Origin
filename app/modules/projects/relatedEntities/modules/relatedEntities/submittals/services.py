from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import and_
from typing import Optional
from enum import Enum

from app.exceptions.models import CustomError
from app.modules.projects.models import Project
from app.modules.projects.relatedEntities.modules.models import Module
from app.modules.projects.relatedEntities.modules.relatedEntities.submittals.models import Submittal
from app.modules.projects.relatedEntities.modules.relatedEntities.submittals.schemas import SubmittalCreateRequest, SubmittalUpdateRequest
from app.utils.query_builder import query_builder


async def create_submittal(
    db: AsyncSession,
    user_id: int,
    body: SubmittalCreateRequest,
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
        raise CustomError(status_code=404, message="Module not found or you have no right to create submittals for it")

    # Check if project has any submissions - prevent creation if solvers have started
    from app.modules.projects.relatedEntities.modules.services import has_project_submissions, get_project_solver_count
    project_has_submissions = await has_project_submissions(db, existingProject)
    if project_has_submissions:
        solver_count = await get_project_solver_count(db, existingProject)
        raise CustomError(
            status_code=422,
            message=f"Cannot create submittal. {solver_count} solver(s) have already started this project. Submittal creation is disabled to protect solver progress."
        )

    # Check if submittal number already exists for this module
    query = select(Submittal.id).where(
        and_(
            Submittal.moduleId == body.moduleId,
            Submittal.requirement_no == body.requirement_no
        )
    )
    existing_submittal = await db.execute(query)
    if existing_submittal.scalar_one_or_none():
        raise CustomError(status_code=422, message=f"Submittal number {body.requirement_no} already exists for this module")

    # Prepare the data for the new submittal
    submittal_data = body.model_dump()
    # Convert enum fields to their string values
    if isinstance(submittal_data.get("type"), Enum):
        submittal_data["type"] = submittal_data["type"].value

    # Create the new submittal instance
    new_submittal = Submittal(**submittal_data)
    db.add(new_submittal)
    await db.commit()
    await db.refresh(new_submittal)

    if not new_submittal:
        raise CustomError(status_code=500, message="Failed to create submittal")

    return new_submittal


async def update_submittal(
    db: AsyncSession,
    user_id: int,
    submittal_id: int,
    body: SubmittalUpdateRequest,
):
    # Get the submittal and check ownership through module and project
    query = select(Submittal).join(Module).join(Project).where(
        and_(
            Submittal.id == submittal_id,
            Project.createdByUserId == user_id
        )
    )
    result = await db.execute(query)
    existing_submittal = result.scalar_one_or_none()

    if not existing_submittal:
        raise CustomError(status_code=404, message="Submittal not found or you have no right to update it")

    # Check if project has any submissions - prevent update if solvers have started
    from app.modules.projects.relatedEntities.modules.services import has_project_submissions, get_project_solver_count
    project_id = existing_submittal.module.projectId
    project_has_submissions = await has_project_submissions(db, project_id)
    if project_has_submissions:
        solver_count = await get_project_solver_count(db, project_id)
        raise CustomError(
            status_code=422,
            message=f"Cannot update submittal. {solver_count} solver(s) have already started this project. Submittal modification is disabled to protect solver progress."
        )

    # Check if submittal number conflicts (if being updated)
    if body.requirement_no is not None and body.requirement_no != existing_submittal.requirement_no:
        query = select(Submittal.id).where(
            and_(
                Submittal.moduleId == existing_submittal.moduleId,
                Submittal.requirement_no == body.requirement_no,
                Submittal.id != submittal_id
            )
        )
        conflicting_submittal = await db.execute(query)
        if conflicting_submittal.scalar_one_or_none():
            raise CustomError(status_code=422, message=f"Submittal number {body.requirement_no} already exists for this module")

    # Update submittal fields
    update_data = body.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        if value is not None:
            if field == "type" and hasattr(value, 'value'):
                # Convert enum to string value for database
                setattr(existing_submittal, field, value.value)
            else:
                setattr(existing_submittal, field, value)

    await db.commit()
    await db.refresh(existing_submittal)
    
    return existing_submittal


async def get_submittal(
    db: AsyncSession,
    submittal_id: int,
):
    query = select(Submittal).where(Submittal.id == submittal_id)
    result = await db.execute(query)
    submittal = result.scalar_one_or_none()
    
    if not submittal:
        raise CustomError(status_code=404, message="Submittal not found")
    
    return submittal


async def list_submittals(
    db: AsyncSession,
    module_id: int,
    page: int = 1,
    limit: int = 10,
):
    filters = {"moduleId": module_id}
    return await query_builder(db, Submittal, filters, page, limit, order_by="requirement_no")


async def delete_submittal(
    db: AsyncSession,
    user_id: int,
    submittal_id: int,
):
    # Get the submittal and check ownership through module and project
    query = select(Submittal).join(Module).join(Project).where(
        and_(
            Submittal.id == submittal_id,
            Project.createdByUserId == user_id
        )
    )
    result = await db.execute(query)
    existing_submittal = result.scalar_one_or_none()

    if not existing_submittal:
        raise CustomError(status_code=404, message="Submittal not found or you have no right to delete it")

    # Check if project has any submissions - prevent deletion if solvers have started
    from app.modules.projects.relatedEntities.modules.services import has_project_submissions, get_project_solver_count
    project_id = existing_submittal.module.projectId
    project_has_submissions = await has_project_submissions(db, project_id)
    if project_has_submissions:
        solver_count = await get_project_solver_count(db, project_id)
        raise CustomError(
            status_code=422,
            message=f"Cannot delete submittal. {solver_count} solver(s) have already started this project. Submittal deletion is disabled to protect solver progress."
        )

    await db.delete(existing_submittal)
    await db.commit()
    
    return {"message": "Submittal deleted successfully"}
