import os
import subprocess
import sys
from pathlib import Path

import pytest
from sqlalchemy import create_engine, event, func, select
from sqlalchemy.orm import Session

from app.application.services import auth_service, usuario_service
from app.domain.usuario import Usuario
from app.infrastructure.models import PasswordResetTokenModel, RefreshTokenModel
from app.infrastructure.repositories import usuario_repository

ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture
def migrated_session(tmp_path):
    """Base SQLite creada por las migraciones, con claves foráneas activas."""
    database_url = f"sqlite:///{tmp_path}/deletion.db"
    subprocess.run(
        [sys.executable, "-m", "alembic", "upgrade", "head"],
        env={**os.environ, "DATABASE_URL": database_url},
        cwd=ROOT,
        check=True,
    )
    engine = create_engine(database_url)

    @event.listens_for(engine, "connect")
    def activar_claves_foraneas(conexion, _registro):
        conexion.execute("PRAGMA foreign_keys=ON")

    with Session(engine) as session:
        yield session
    engine.dispose()


@pytest.mark.integration
def test_deleting_a_user_removes_their_tokens(migrated_session):
    db = migrated_session
    usuario = usuario_repository.guardar(
        Usuario(id=0, name="Ana Example", email="ana@example.com"), db=db
    )
    auth_service.create_refresh_token(usuario.id, db)
    auth_service.create_reset_token(usuario, db)

    usuario_service.eliminar_usuario(usuario.id, db=db)

    assert usuario_repository.obtener(usuario.id, db=db) is None
    for modelo in (RefreshTokenModel, PasswordResetTokenModel):
        assert db.scalar(select(func.count()).select_from(modelo)) == 0
