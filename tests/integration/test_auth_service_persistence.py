import pytest


@pytest.mark.integration
def test_revoke_all_sessions_marks_user_refresh_tokens_revoked(session, user):
    from app.application.services.auth_service import create_refresh_token, revoke_all_sessions
    from app.infrastructure.models.refresh_token_model import RefreshTokenModel

    create_refresh_token(user.id, session)
    revoke_all_sessions(user.id, session)

    tokens = session.query(RefreshTokenModel).filter_by(usuario_id=user.id).all()
    assert len(tokens) == 1
    assert tokens[0].revocado_en is not None
