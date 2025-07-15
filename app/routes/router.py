from fastapi import APIRouter
from app.modules.users.routers import user_router
from app.modules.files.routers import file_router
from app.modules.predefines.routers import predefine_router
from app.modules.projects.routers import project_router
from app.modules.submissions.submissionForProject.routers import submission_for_project_router
from app.modules.submissions.submissionForModule.routers import submission_for_module_router
from app.modules.submissions.submissionForSubmittal.routers import submission_for_submittal_router
from app.modules.projects.relatedEntities.judges.router import judgeRouter as judge_router
from app.modules.projects.relatedEntities.dashboard.router import router as dashboard_router
from app.modules.scoring.router import router as scoring_router
from app.modules.users.relatedEntities.pointTransactions.router import router as point_transactions_router
from app.modules.leaderboard.router import router as leaderboard_router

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
router.include_router(judge_router, prefix="/projects/project_judges", tags=["Project Judges"])
router.include_router(dashboard_router, prefix="/projects", tags=["Project Dashboard"])
router.include_router(scoring_router, prefix="", tags=["Scoring"])
router.include_router(point_transactions_router, prefix="", tags=["Point Transactions"])
router.include_router(leaderboard_router, prefix="", tags=["Leaderboard"])


