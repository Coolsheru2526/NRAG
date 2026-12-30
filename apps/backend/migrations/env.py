from logging.config import fileConfig

from alembic import context
from sqlalchemy import engine_from_config, pool

from nexus.auth.models import User, Workspace  # noqa: F401
from nexus.chunking.models import ChildChunk, ParentChunk  # noqa: F401
from nexus.database.base import Base
from nexus.graph.models import EntityNode, GraphContribution, RelationshipAssertion  # noqa: F401
from nexus.ingestion.models import (  # noqa: F401
    Document,
    IngestionRun,
    PipelineVersion,
    Publication,
    SourceObject,
)
from nexus.memory.models import (  # noqa: F401
    Consent,
    ConversationSummary,
    MemoryPolicy,
    StructuredMemory,
)
from nexus.platform.audit import AuditEvent  # noqa: F401
from nexus.platform.config import get_settings

config = context.config
if config.config_file_name:
    fileConfig(config.config_file_name)
config.set_main_option("sqlalchemy.url", get_settings().database_url.replace("+aiosqlite", ""))
target_metadata = Base.metadata


def run_migrations_offline() -> None:
    context.configure(
        url=config.get_main_option("sqlalchemy.url"),
        target_metadata=target_metadata,
        literal_binds=True,
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
