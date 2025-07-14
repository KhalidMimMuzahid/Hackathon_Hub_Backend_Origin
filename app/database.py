
# from sqlalchemy.ext.declarative import  declarative_base
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker , declarative_base
from app.config import Config
from urllib.parse import quote_plus
import asyncio
import asyncpg
# DATABASE_URL= 'postgresql://{username}:{password}@localhost:{port_no_that_used_postgresql}/{databaseName}'
# DATABASE_URL = f"postgresql+asyncpg://{Config.DB_USER}:{Config.DB_PASS}@localhost:5433/{Config.DB_NAME}"
# encoded_password = quote_plus(Config.DB_PASS)

DATABASE_URL = (
    f"postgresql+asyncpg://"
    f"{Config.DB_USER}:"
    f"{Config.DB_PASS}@"
    f"{Config.DB_HOST}:"
    f"{Config.DB_PORT}/"
    f"{Config.DB_NAME}"
)

print("\n\n________________: ",DATABASE_URL, "\n\n")


engine = create_async_engine(DATABASE_URL, echo=True)

async_session = sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)
Base = declarative_base()

# 3) import all your models *here*, so that they attach to Base.metadata
import app.modules.projects.models
import app.modules.users.models
import app.modules.files.models
import app.modules.projects.relatedEntities.arrangements.models
import app.modules.projects.relatedEntities.configurations.models
import app.modules.projects.relatedEntities.rewards.models
import app.modules.projects.relatedEntities.achievements.models
import app.modules.projects.relatedEntities.modules.relatedEntities.standard.models
import app.modules.projects.relatedEntities.modules.relatedEntities.requirements.models
import app.modules.projects.relatedEntities.modules.relatedEntities.submittals.models
import app.modules.projects.relatedEntities.modules.models
import app.modules.projects.relatedEntities.judges.models
import app.modules.users.relatedEntities.pointTransactions.models
import app.modules.leaderboard.models
import app.modules.submissions.submissionForProject.models
import app.modules.submissions.submissionForModule.models
import app.modules.submissions.submissionForSubmittal.models


async def init_db():
    async with engine.begin() as conn:
        # This will create all tables which do not yet exist.
        await conn.run_sync(Base.metadata.create_all)


# async def close_db():
#     await engine.dispose()


async def get_db():
    async with async_session() as session:
        yield session
