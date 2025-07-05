from fastapi import APIRouter
from app.modules.predefines.projectCategories.routers import project_category_router

predefines_router = APIRouter()



# calling a router depends on prefix
predefines_router.include_router(project_category_router, prefix="/project_categories")