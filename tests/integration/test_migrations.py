import os
import subprocess
import sys
from pathlib import Path

import pytest
from sqlalchemy import create_engine, inspect

ROOT = Path(__file__).resolve().parents[2]


def _alembic(database_url: str, *args: str) -> None:
    subprocess.run(
        [sys.executable, "-m", "alembic", *args],
        env={**os.environ, "DATABASE_URL": database_url},
        cwd=ROOT,
        check=True,
    )


def _columns(database_url: str, table: str) -> set[str]:
    engine = create_engine(database_url)
    try:
        return {column["name"] for column in inspect(engine).get_columns(table)}
    finally:
        engine.dispose()


@pytest.mark.integration
def test_account_security_migration_upgrades_and_downgrades(tmp_path):
    database_url = f"sqlite:///{tmp_path}/migrations.db"
    new_columns = {"intentos_fallidos", "bloqueado_hasta", "token_version"}

    _alembic(database_url, "upgrade", "head")
    assert new_columns <= _columns(database_url, "usuarios")
    assert "familia_id" in _columns(database_url, "refresh_tokens")

    _alembic(database_url, "downgrade", "base")
    tables_after_downgrade = _table_names(database_url)
    assert "usuarios" not in tables_after_downgrade
    assert "refresh_tokens" not in tables_after_downgrade

    _alembic(database_url, "upgrade", "head")
    assert new_columns <= _columns(database_url, "usuarios")


def _table_names(database_url: str) -> set[str]:
    engine = create_engine(database_url)
    try:
        return set(inspect(engine).get_table_names())
    finally:
        engine.dispose()


def _execute(database_url: str, *statements: str) -> list:
    engine = create_engine(database_url)
    try:
        with engine.begin() as connection:
            result = []
            for statement in statements:
                cursor = connection.exec_driver_sql(statement)
                result = cursor.fetchall() if cursor.returns_rows else result
            return result
    finally:
        engine.dispose()


SEED_BEFORE_B06 = (
    "INSERT INTO usuarios (name, email, fecha_registro, zona_horaria, role) "
    "VALUES ('Ana', 'ana@x.cl', '2026-11-01 00:00:00', 'UTC', 'usuario')",
    "INSERT INTO categorias (nombre, descripcion, activa, orden_prioridad) "
    "VALUES ('Éxito', 'Metas', 1, 1)",
    "INSERT INTO habitos (usuario_id, categoria_id, nombre, frecuencia_semanal, estado, "
    "fecha_creacion) VALUES (1, 1, 'Correr', 3, 'ACTIVO', '2026-11-01 00:00:00')",
    "INSERT INTO refresh_tokens (jti, familia_id, usuario_id, token_hash, expira_en) "
    "VALUES ('jti-1', 'familia-1', 1, 'hash', '2027-01-01 00:00:00')",
)


@pytest.mark.integration
def test_integrity_migration_keeps_data_and_backfills_category_key(tmp_path):
    database_url = f"sqlite:///{tmp_path}/b06.db"
    _alembic(database_url, "upgrade", "9b3e6d1a4c58")
    _execute(database_url, *SEED_BEFORE_B06)

    _alembic(database_url, "upgrade", "head")

    assert _execute(database_url, "SELECT nombre, nombre_normalizado FROM categorias") == [
        ("Éxito", "éxito")
    ]
    assert _execute(database_url, "SELECT COUNT(*) FROM habitos") == [(1,)]
    assert _execute(database_url, "SELECT COUNT(*) FROM refresh_tokens") == [(1,)]

    _alembic(database_url, "downgrade", "9b3e6d1a4c58")
    assert "nombre_normalizado" not in _columns(database_url, "categorias")
    assert _execute(database_url, "SELECT COUNT(*) FROM habitos") == [(1,)]


@pytest.mark.integration
def test_integrity_migration_stops_when_duplicates_exist(tmp_path):
    database_url = f"sqlite:///{tmp_path}/b06-dup.db"
    _alembic(database_url, "upgrade", "9b3e6d1a4c58")
    _execute(
        database_url,
        *SEED_BEFORE_B06,
        "INSERT INTO categorias (nombre, descripcion, activa, orden_prioridad) "
        "VALUES ('éxito', 'Duplicada', 1, 1)",
    )

    with pytest.raises(subprocess.CalledProcessError):
        _alembic(database_url, "upgrade", "head")
    assert "nombre_normalizado" not in _columns(database_url, "categorias")
