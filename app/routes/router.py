from fastapi import APIRouter
from app.modules.users.routers import user_router
from app.modules.files.routers import file_router
from app.modules.predefines.routers import predefines_router

# middlewares
# creating a router
router = APIRouter()

# calling a router depends on prefix
router.include_router(user_router, prefix="/users", tags=["Users"])
router.include_router(file_router, prefix="/files", tags=["Files"])
router.include_router(predefines_router, prefix="/predefines", tags=["Predefines"])


