from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import and_, func
from typing import Optional, Dict
from fastapi import UploadFile
from enum import Enum

from app.exceptions.models import CustomError
from app.modules.projects.models import Project
from app.modules.projects.relatedEntities.modules.models import Module
from app.modules.projects.relatedEntities.modules.schemas import ModuleCreateRequest, ModuleUpdateRequest
from app.modules.files.services import upload_file
from app.utils.query_builder import query_builder
from app.modules.submissions.submissionForProject.models import SubmissionForProject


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

    # Basic validation for points
    if body.points <= 0:
        raise CustomError(status_code=422, message="Module points must be greater than 0")

    # Validate module points allocation
    await validate_module_points(db, body.projectId, body.points)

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

    # Validate module points allocation if points are being updated
    if body.points is not None:
        # Basic validation for points
        if body.points <= 0:
            raise CustomError(status_code=422, message="Module points must be greater than 0")

        await validate_module_points(db, existing_module.projectId, body.points, exclude_module_id=module_id)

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
    modules_result = await query_builder(db, Module, filters, page, limit, order_by="module_no")

    # Add point allocation information to the response
    point_allocation = await calculate_project_point_allocation(db, project_id)

    # Add solver count and submission status
    solver_count = await get_project_solver_count(db, project_id)
    has_submissions = await has_project_submissions(db, project_id)

    # Enhance the response with point information and solver data
    if isinstance(modules_result, dict) and "data" in modules_result:
        modules_result["meta_data"].additional = {
            "point_allocation": point_allocation,
            "solver_count": solver_count,
            "has_submissions": has_submissions,
            "can_delete_modules": not has_submissions
        }


    return modules_result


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

    # Check if project has any submissions - prevent deletion if solvers have started
    project_has_submissions = await has_project_submissions(db, existing_module.projectId)
    if project_has_submissions:
        solver_count = await get_project_solver_count(db, existing_module.projectId)
        raise CustomError(
            status_code=422,
            message=f"Cannot delete module. {solver_count} solver(s) have already started this project. Module deletion is disabled to protect solver progress."
        )

    await db.delete(existing_module)
    await db.commit()

    return {"message": "Module deleted successfully"}


# Point Management Functions

async def calculate_project_point_allocation(db: AsyncSession, project_id: int) -> Dict[str, int]:
    """
    Calculate point allocation for a project
    Returns: {
        'total_points': int,      # Total project points
        'allocated_points': int,  # Points allocated to modules
        'remaining_points': int   # Points available for new modules
    }
    """
    # Get project total points
    project_query = select(Project.points).where(Project.id == project_id)
    project_result = await db.execute(project_query)
    project_points = project_result.scalar()

    if project_points is None:
        raise CustomError(status_code=404, message="Project not found")

    # Calculate total allocated points from modules
    allocated_query = select(func.coalesce(func.sum(Module.points), 0)).where(Module.projectId == project_id)
    allocated_result = await db.execute(allocated_query)
    allocated_points = allocated_result.scalar() or 0

    remaining_points = project_points - allocated_points

    return {
        'total_points': project_points,
        'allocated_points': allocated_points,
        'remaining_points': remaining_points
    }


async def validate_module_points(
    db: AsyncSession,
    project_id: int,
    new_points: int,
    exclude_module_id: Optional[int] = None
) -> Dict[str, int]:
    """
    Validate if new module points can be allocated without exceeding project total

    Args:
        project_id: ID of the project
        new_points: Points to be allocated to the module
        exclude_module_id: Module ID to exclude from calculation (for updates)

    Returns:
        Point allocation info if valid

    Raises:
        CustomError if points exceed available allocation
    """
    # Get current point allocation
    point_info = await calculate_project_point_allocation(db, project_id)

    # If updating a module, add back its current points to available pool
    if exclude_module_id:
        module_query = select(Module.points).where(Module.id == exclude_module_id)
        module_result = await db.execute(module_query)
        current_module_points = module_result.scalar()

        if current_module_points:
            point_info['remaining_points'] += current_module_points
            point_info['allocated_points'] -= current_module_points

    # Check if new points exceed remaining points
    if new_points > point_info['remaining_points']:
        raise CustomError(
            status_code=422,
            message=f"Module points ({new_points}) exceed remaining project points ({point_info['remaining_points']}). "
                   f"Project total: {point_info['total_points']}, "
                   f"Currently allocated: {point_info['allocated_points']}"
        )

    # Update the allocation info with new points
    point_info['allocated_points'] += new_points
    point_info['remaining_points'] -= new_points

    return point_info


async def get_project_solver_count(db: AsyncSession, project_id: int) -> int:
    """
    Get the count of solvers who have started this project
    """
    query = select(func.count(SubmissionForProject.id)).where(SubmissionForProject.project == project_id)
    result = await db.execute(query)
    return result.scalar() or 0


async def has_project_submissions(db: AsyncSession, project_id: int) -> bool:
    """
    Check if the project has any submissions (at least one solver started)
    """
    query = select(SubmissionForProject.id).where(SubmissionForProject.project == project_id).limit(1)
    result = await db.execute(query)
    return result.scalar() is not None
