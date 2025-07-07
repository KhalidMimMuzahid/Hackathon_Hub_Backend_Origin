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
        raise CustomError(status_code=409, message="Arrangement already exists for this project")

    arrangementData = body.model_dump()
    new_arrangement = Arrangement(**arrangementData)
    db.add(new_arrangement)
    await db.commit()
    await db.refresh(new_arrangement)
    if not new_arrangement:
        raise CustomError(status_code=401, message="Something Went Wrong")
    return new_arrangement