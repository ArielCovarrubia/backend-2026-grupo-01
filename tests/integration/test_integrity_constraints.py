import unicodedata
from datetime import date, datetime

import pytest
from sqlalchemy.exc import IntegrityError

from app.domain.exceptions import ConflictoError
from app.infrastructure.models import CategoriaModel, HabitoModel, RegistroHabitoModel


def _habito(usuario_id: int, categoria_id: int, nombre: str = "Correr") -> HabitoModel:
    return HabitoModel(
        usuario_id=usuario_id,
        categoria_id=categoria_id,
        nombre=nombre,
        frecuencia_semanal=3,
        estado="ACTIVO",
        fecha_creacion=datetime.now(),
    )


def _categoria(session, nombre: str = "Ejercicio") -> CategoriaModel:
    categoria = CategoriaModel(nombre=nombre, descripcion="Integridad", activa=True)
    session.add(categoria)
    session.commit()
    return categoria


@pytest.mark.integration
def test_db_rejects_duplicate_habit_name_for_same_user(session, user):
    categoria = _categoria(session)
    session.add(_habito(user.id, categoria.id))
    session.commit()

    session.add(_habito(user.id, categoria.id))
    with pytest.raises(IntegrityError):
        session.commit()
    session.rollback()


@pytest.mark.integration
def test_db_rejects_two_records_for_same_habit_and_date(session, user):
    categoria = _categoria(session)
    habito = _habito(user.id, categoria.id)
    session.add(habito)
    session.commit()

    for _ in range(2):
        session.add(
            RegistroHabitoModel(
                habito_id=habito.id, fecha_registro=date(2026, 11, 1), creado_en=datetime.now()
            )
        )
    with pytest.raises(IntegrityError):
        session.commit()
    session.rollback()


@pytest.mark.integration
@pytest.mark.parametrize(
    "duplicado",
    ["éxito", "ÉXITO", "  Éxito ", unicodedata.normalize("NFD", "Éxito")],
)
def test_category_names_with_accents_are_unique(session, duplicado):
    from app.application.services.categoria_service import crear_categoria

    crear_categoria("Éxito", "Original", db=session)

    with pytest.raises(ConflictoError):
        crear_categoria(duplicado, "Duplicada", db=session)

    session.add(CategoriaModel(nombre=duplicado, descripcion="Sin servicio", activa=True))
    with pytest.raises(IntegrityError):
        session.commit()
    session.rollback()


@pytest.mark.integration
def test_renaming_category_updates_normalized_key(session):
    from app.application.services.categoria_service import (
        actualizar_categoria,
        crear_categoria,
    )

    categoria = crear_categoria("Sueño", "Descanso", db=session)
    actualizar_categoria(categoria.id, campos_modificados={"nombre"}, nombre="Descanso", db=session)

    guardada = session.query(CategoriaModel).filter_by(id=categoria.id).one()
    assert guardada.nombre_normalizado == "descanso"
    crear_categoria("SUEÑO", "El nombre anterior queda libre", db=session)


@pytest.mark.integration
def test_db_enforces_foreign_keys(session):
    categoria = _categoria(session)
    session.add(_habito(usuario_id=999_999, categoria_id=categoria.id))
    with pytest.raises(IntegrityError):
        session.commit()
    session.rollback()


@pytest.mark.integration
def test_deleted_user_id_is_not_reused(session, create_user):
    from app.application.services.usuario_service import eliminar_usuario

    eliminado = create_user(email="borrado@x.cl")
    eliminar_usuario(eliminado.id, db=session)

    nuevo = create_user(email="nuevo@x.cl")
    assert nuevo.id > eliminado.id
