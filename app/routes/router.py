from fastapi import APIRouter
from app.modules.users.routers import user_router
from app.modules.files.routers import file_router
from app.modules.predefines.routers import predefine_router
from app.modules.projects.routers import project_router
from app.modules.submissions.submissionForProject.routers import submission_for_project_router
from app.modules.submissions.submissionForModule.routers import submission_for_module_router
from app.modules.submissions.submissionForSubmittal.routers import submission_for_submittal_router

# middlewares
# creating a router
router = APIRouter()

# calling a router depends on prefix
router.include_router(user_router, prefix="/users", tags=["Users"])
router.include_router(predefine_router, prefix="/predefines", tags=["Predefines"])
router.include_router(project_router, prefix="/projects", tags=["Projects"])
router.include_router(file_router, prefix="/files", tags=["Files"])
router.include_router(submission_for_project_router, prefix="/submissions/projects", tags=["Project Submissions"])
router.include_router(submission_for_module_router, prefix="/submissions/modules", tags=["Module Submissions"])
router.include_router(submission_for_submittal_router, prefix="/submissions/submittals", tags=["Submittal Submissions"])


