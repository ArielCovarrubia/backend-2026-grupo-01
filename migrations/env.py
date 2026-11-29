import os
from logging.config import fileConfig

from alembic import context
from sqlalchemy import engine_from_config, pool

import app.infrastructure.models  # noqa: F401
from app.infrastructure.database import DATABASE_URL, Base

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    url = os.getenv("DATABASE_URL", DATABASE_URL)
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    configuration = config.get_section(config.config_ini_section) or {}
    configuration["sqlalchemy.url"] = os.getenv("DATABASE_URL", DATABASE_URL)
    connectable = engine_from_config(
        configuration,
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        if connection.dialect.name == "sqlite":
            # El modo batch recrea tablas; con claves foráneas activas, borrar una tabla
            # padre dispararía CASCADE o RESTRICT sobre sus hijas. Se desactivan durante
            # la migración y se verifica la integridad al final.
            connection.exec_driver_sql("PRAGMA foreign_keys=OFF")
            connection.commit()
        context.configure(connection=connection, target_metadata=target_metadata)

        with context.begin_transaction():
            context.run_migrations()

        if connection.dialect.name == "sqlite":
            violaciones = connection.exec_driver_sql("PRAGMA foreign_key_check").fetchall()
            if violaciones:
                raise RuntimeError(f"La migración dejó claves foráneas inválidas: {violaciones}")


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
