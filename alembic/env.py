# from logging.config import fileConfig
# import os
# import sys

# from sqlalchemy import engine_from_config
# from sqlalchemy import pool

# from alembic import context

# # Add the app directory to the path
# sys.path.append(os.path.dirname(os.path.dirname(__file__)))

# # Import your models
# from app.database import Base


# from app.modules.projects.models import Project
# from app.modules.users.models import User
# from sqlalchemy.orm import relationship

# # User.projects = relationship("Project", back_populates="createdBy", cascade="all, delete")

# from app.modules.files.models import File
# from app.modules.projects.relatedEntities.arrangements.models import Arrangement
# from app.modules.projects.relatedEntities.configurations.models import Configuration
# from app.modules.projects.relatedEntities.rewards.models import Reward
# from app.modules.projects.relatedEntities.achievements.models import Achievement
# from app.modules.projects.relatedEntities.modules.relatedEntities.standard.models import Standard
# from app.modules.projects.relatedEntities.modules.relatedEntities.requirements.models import Requirement
# from app.modules.projects.relatedEntities.modules.relatedEntities.submittals.models import Submittal
# from app.modules.projects.relatedEntities.modules.models import Module
# # this is the Alembic Config object, which provides
# # access to the values within the .ini file in use.
# config = context.config

# # Set the database URL from environment variable (sync version for alembic)
# from app.config import Config
# sync_database_url = (
#     f"postgresql://"
#     f"{Config.DB_USER}:"
#     f"{Config.DB_PASS}@"
#     f"{Config.DB_HOST}:"
#     f"{Config.DB_PORT}/"
#     f"{Config.DB_NAME}"
# )
# config.set_main_option("sqlalchemy.url", sync_database_url)

# # Interpret the config file for Python logging.
# # This line sets up loggers basically.
# if config.config_file_name is not None:
#     fileConfig(config.config_file_name)

# # add your model's MetaData object here
# # for 'autogenerate' support
# target_metadata = Base.metadata

# # other values from the config, defined by the needs of env.py,
# # can be acquired:
# # my_important_option = config.get_main_option("my_important_option")
# # ... etc.

# User.projects = relationship("Project", back_populates="createdBy", cascade="all, delete")

# def run_migrations_offline() -> None:
#     """Run migrations in 'offline' mode.

#     This configures the context with just a URL
#     and not an Engine, though an Engine is acceptable
#     here as well.  By skipping the Engine creation
#     we don't even need a DBAPI to be available.

#     Calls to context.execute() here emit the given string to the
#     script output.

#     """
#     url = config.get_main_option("sqlalchemy.url")
#     context.configure(
#         url=url,
#         target_metadata=target_metadata,
#         literal_binds=True,
#         dialect_opts={"paramstyle": "named"},
#     )

#     with context.begin_transaction():
#         context.run_migrations()


# def run_migrations_online() -> None:
#     """Run migrations in 'online' mode.

#     In this scenario we need to create an Engine
#     and associate a connection with the context.

#     """
#     connectable = engine_from_config(
#         config.get_section(config.config_ini_section, {}),
#         prefix="sqlalchemy.",
#         poolclass=pool.NullPool,
#     )

#     with connectable.connect() as connection:
#         context.configure(
#             connection=connection, target_metadata=target_metadata
#         )

#         with context.begin_transaction():
#             context.run_migrations()


# if context.is_offline_mode():
#     run_migrations_offline()
# else:
#     run_migrations_online()





# alembic/env.py
import os, sys
from logging.config import fileConfig
from sqlalchemy import engine_from_config, pool
from alembic import context

# ensure `app/` is on the path
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

# pull in your shared Base *and* all models via side‐effects
from app.database import Base

# configure the URL
from app.config import Config
sync_url = f"postgresql://{Config.DB_USER}:{Config.DB_PASS}@{Config.DB_HOST}:{Config.DB_PORT}/{Config.DB_NAME}"
config = context.config
config.set_main_option("sqlalchemy.url", sync_url)

# logging
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata

def run_migrations_offline():
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url, target_metadata=target_metadata,
        literal_binds=True, dialect_opts={"paramstyle": "named"}
    )
    with context.begin_transaction():
        context.run_migrations()

def run_migrations_online():
    connectable = engine_from_config(
        config.get_section(config.config_ini_section),
        prefix="sqlalchemy.", poolclass=pool.NullPool
    )
    with connectable.connect() as conn:
        context.configure(connection=conn, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()

if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
