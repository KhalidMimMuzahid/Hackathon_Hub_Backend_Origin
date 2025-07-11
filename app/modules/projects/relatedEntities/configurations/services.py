from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.modules.projects.relatedEntities.configurations.schemas import (
    ProjectConfigurationCreateRequest)
from app.modules.projects.relatedEntities.configurations.models import Configuration
from app.modules.projects.models import Project
from app.exceptions.models import CustomError

async def create_project_configuration(
    db: AsyncSession,
    user_id: int,
    body: ProjectConfigurationCreateRequest,
):
    query = select(Project.id).where((Project.id == body.projectId) & (Project.createdByUserId == user_id))
    resultForExistingProject = await db.execute(query)
    existingProject = resultForExistingProject.scalar_one_or_none()

    if not existingProject:
        raise CustomError(status_code=404, message="Project not found or you have no right to update it")

    query = select(Configuration.id).where(Configuration.projectId == body.projectId)
    resultForExistingConfiguration = await db.execute(query)
    existingConfiguration = resultForExistingConfiguration.scalar_one_or_none()

    if existingConfiguration:
        raise CustomError(status_code=409, message="Configuration already exists for this project")

    configurationData = body.model_dump()
    new_configuration = Configuration(**configurationData)
    # new_configuration = Configuration(
    #     projectId = body.projectId,
    #     guestViewable = body.guestViewable,
    #     enabledDiscussion = body.enabledDiscussion,
    #     individual = body.individual,
    #     team = body.team,
    #     teamSizeMin = body.teamSizeMin,
    #     teamSizeMax = body.teamSizeMax,
    #     pointShare = body.pointShare,
    # )
    db.add(new_configuration)
    await db.commit()
    await db.refresh(new_configuration)
    if not new_configuration:
        raise CustomError(status_code=401, message="Something Went Wrong")
    return new_configuration


async def update_project_configuration(
    db: AsyncSession,
    user_id: int,
    body: ProjectConfigurationCreateRequest,
):
    # Check if user owns the project
    query = select(Project.id).where((Project.id == body.projectId) & (Project.createdByUserId == user_id))
    resultForExistingProject = await db.execute(query)
    existingProject = resultForExistingProject.scalar_one_or_none()

    if not existingProject:
        raise CustomError(status_code=404, message="Project not found or you have no right to update it")

    # Check if configuration exists
    query = select(Configuration).where(Configuration.projectId == body.projectId)
    result = await db.execute(query)
    existing_configuration = result.scalar_one_or_none()

    if not existing_configuration:
        raise CustomError(status_code=404, message="Project configuration not found")

    # Update configuration
    existing_configuration.guestViewable = body.guestViewable
    existing_configuration.enabledDiscussion = body.enabledDiscussion
    existing_configuration.individual = body.individual
    existing_configuration.team = body.team
    existing_configuration.teamSizeMin = body.teamSizeMin
    existing_configuration.teamSizeMax = body.teamSizeMax
    # Convert enum to string value for database
    existing_configuration.pointShare = body.pointShare.value if hasattr(body.pointShare, 'value') else body.pointShare

    await db.commit()
    await db.refresh(existing_configuration)

    return existing_configuration


async def get_project_configuration(
    db: AsyncSession,
    project_id: int,
):
    query = select(Configuration).where(Configuration.projectId == project_id)
    result = await db.execute(query)
    configuration = result.scalar_one_or_none()

    if not configuration:
        raise CustomError(status_code=404, message="Configuration not found")

    return configuration