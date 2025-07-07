from fastapi import APIRouter
from app.modules.predefines.projectCategories.routers import project_category_router

predefine_router = APIRouter()



# calling a router depends on prefix
predefine_router.include_router(project_category_router, prefix="/project_categories")