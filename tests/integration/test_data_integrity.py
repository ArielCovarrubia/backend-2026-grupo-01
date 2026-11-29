from datetime import date

import pytest

from app.domain.exceptions import ConflictoError


@pytest.mark.integration
def test_habit_names_are_unique_per_user_and_record_date_is_unique(session, create_user):
    from app.application.services.categoria_service import crear_categoria
    from app.application.services.habito_service import crear_habito
    from app.application.services.registro_service import crear_registro_habito

    first_user = create_user(email="first-owner@x.cl")
    second_user = create_user(email="second-owner@x.cl")
    category = crear_categoria("Daily", "Integration category", db=session)
    habit = crear_habito(first_user.id, category.id, "Walking", 3, db=session)

    with pytest.raises(ConflictoError):
        crear_habito(first_user.id, category.id, "Walking", 4, db=session)

    second_habit = crear_habito(second_user.id, category.id, "Walking", 3, db=session)
    assert second_habit.usuario_id == second_user.id

    record_date = date.today()
    crear_registro_habito(habit.id, record_date, db=session)
    with pytest.raises(ConflictoError):
        crear_registro_habito(habit.id, record_date, db=session)


@pytest.mark.integration
def test_user_category_habit_and_record_relationships_persist(session, create_user):
    from app.application.services.categoria_service import crear_categoria
    from app.application.services.habito_service import crear_habito
    from app.application.services.registro_service import crear_registro_habito
    from app.infrastructure.models import (
        CategoriaModel,
        HabitoModel,
        RegistroHabitoModel,
        UsuarioModel,
    )

    user = create_user(email="relations@x.cl")
    category = crear_categoria("Wellness", "Relationship category", db=session)
    habit = crear_habito(user.id, category.id, "Stretching", 5, db=session)
    crear_registro_habito(habit.id, date.today(), db=session)

    stored_user = session.query(UsuarioModel).filter_by(id=user.id).one()
    stored_category = session.query(CategoriaModel).filter_by(id=category.id).one()
    stored_habit = session.query(HabitoModel).filter_by(id=habit.id).one()
    stored_record = session.query(RegistroHabitoModel).filter_by(habito_id=habit.id).one()

    assert stored_habit in stored_user.habitos
    assert stored_habit in stored_category.habitos
    assert stored_record in stored_habit.registros


@pytest.mark.integration
def test_password_reset_token_can_only_be_consumed_once(session, user):
    from app.application.services.auth_service import create_reset_token, reset_password

    token = create_reset_token(user, session)

    assert reset_password(token, "new-password-for-integration", session)
    assert not reset_password(token, "another-password-for-integration", session)


@pytest.mark.integration
def test_deleting_user_removes_refresh_and_password_reset_tokens(session, user):
    from app.application.services.auth_service import create_refresh_token, create_reset_token
    from app.application.services.usuario_service import eliminar_usuario
    from app.infrastructure.models.password_reset_token_model import PasswordResetTokenModel
    from app.infrastructure.models.refresh_token_model import RefreshTokenModel
    from app.infrastructure.repositories import usuario_repository

    create_refresh_token(user.id, session)
    create_reset_token(user, session)

    eliminar_usuario(user.id, db=session)

    assert usuario_repository.obtener(user.id, db=session) is None
    assert session.query(RefreshTokenModel).count() == 0
    assert session.query(PasswordResetTokenModel).count() == 0
