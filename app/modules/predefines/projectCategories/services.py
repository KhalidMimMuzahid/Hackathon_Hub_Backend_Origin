

from sqlalchemy.ext.asyncio import AsyncSession
from app.exceptions.models import CustomError
from app.common.types import TAuth
from app.modules.predefines.projectCategories.models import PredefinedProjectCategory
from app.utils.query_builder import  query_builder



async def create_project_category (db: AsyncSession, auth: TAuth, title: str):
    user_id = int(auth["id"])  
    new_category = PredefinedProjectCategory(title =title, createdByUserId= user_id)
    db.add(new_category)
    await db.commit()
    await db.refresh(new_category)
    if not new_category:
        raise CustomError(status_code=401, message="Something Went Wrong")
    return new_category



async def list_project_categories(db: AsyncSession,page, limit, title):
    filters = {"title": title}  # Dynamic filters
    return await query_builder(db, PredefinedProjectCategory, filters, page, limit)
