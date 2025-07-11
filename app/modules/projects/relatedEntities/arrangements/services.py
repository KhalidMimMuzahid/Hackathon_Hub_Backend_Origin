from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.modules.projects.relatedEntities.arrangements.schemas import ArrangementCreateRequest
from app.modules.projects.relatedEntities.configurations.models import Configuration
from app.modules.projects.models import Project
from app.exceptions.models import CustomError
from app.modules.projects.relatedEntities.arrangements.models import Arrangement



async def create_arrangement(
    db: AsyncSession,
    user_id: int,
    body: ArrangementCreateRequest,
):
    query = select(Project.id).where((Project.id == body.projectId) & (Project.createdByUserId == user_id))
    resultForExistingProject = await db.execute(query)
    existingProject = resultForExistingProject.scalar_one_or_none()

    if not existingProject:
        raise CustomError(status_code=404, message="Project not found or you have no right to update it")

    query = select(Arrangement.id).where(Arrangement.projectId == body.projectId)
    resultForExistingArrangement = await db.execute(query)
    existingArrangement = resultForExistingArrangement.scalar_one_or_none()

    if existingArrangement:
        raise CustomError(status_code=409, message="Arrangement already created for this project")

    arrangementData = body.model_dump()
    new_arrangement = Arrangement(**arrangementData)
    db.add(new_arrangement)
    await db.commit()
    await db.refresh(new_arrangement)
    if not new_arrangement:
        raise CustomError(status_code=401, message="Something Went Wrong")
    return new_arrangement

async def update_arrangement(
    db: AsyncSession,
    user_id: int,
    body: ArrangementCreateRequest,
):
    # Check if user owns the project
    query = select(Project.id).where((Project.id == body.projectId) & (Project.createdByUserId == user_id))
    resultForExistingProject = await db.execute(query)
    existingProject = resultForExistingProject.scalar_one_or_none()

    if not existingProject:
        raise CustomError(status_code=404, message="Project not found or you have no right to update it")

    # Check if arrangement exists
    query = select(Arrangement).where(Arrangement.projectId == body.projectId)
    result = await db.execute(query)
    existing_arrangement = result.scalar_one_or_none()

    if not existing_arrangement:
        raise CustomError(status_code=404, message="Arrangement not found")

    # Update arrangement
    existing_arrangement.eventStartsOn = body.eventStartsOn
    existing_arrangement.eventEndsOn = body.eventEndsOn
    existing_arrangement.eventLocation = body.eventLocation
    existing_arrangement.latitude = body.latitude
    existing_arrangement.longitude = body.longitude
    existing_arrangement.publishedOn = body.publishedOn
    existing_arrangement.expiredOn = body.expiredOn

    await db.commit()
    await db.refresh(existing_arrangement)

    return existing_arrangement


async def get_arrangement(
    db: AsyncSession,
    project_id: int,
):
    query = select(Arrangement).where(Arrangement.projectId == project_id)
    result = await db.execute(query)
    arrangement = result.scalar_one_or_none()

    if not arrangement:
        raise CustomError(status_code=404, message="Arrangement not found")

    return arrangement