from fastapi import APIRouter
from app.modules.users.routers import user_router
# middlewares
# creating a router 
router = APIRouter()

# calling a router depends on prefix
router.include_router(user_router, prefix="/users", tags=["Users"]) 

