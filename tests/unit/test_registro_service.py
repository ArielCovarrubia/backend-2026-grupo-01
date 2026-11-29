from datetime import UTC, datetime, timedelta
from types import SimpleNamespace

import pytest

from app.domain.exceptions import ReglaNegocioError
from app.domain.habito import EstadoHabito


def _patch_memory_repositories(monkeypatch):
    from app.application.services import registro_service

    habit = SimpleNamespace(id=8, usuario_id=4, estado=EstadoHabito.ACTIVO)
    user = SimpleNamespace(zona_horaria="UTC")
    saved = []

    monkeypatch.setattr(registro_service.habito_repository, "obtener", lambda *_a, **_k: habit)
    monkeypatch.setattr(registro_service.usuario_repository, "obtener", lambda *_a, **_k: user)
    monkeypatch.setattr(
        registro_service.registro_repository,
        "existe_registro_en_fecha",
        lambda *_a, **_k: False,
    )

    def save(record, **_kwargs):
        saved.append(record)
        return record

    monkeypatch.setattr(registro_service.registro_repository, "guardar", save)
    return registro_service, saved


@pytest.mark.parametrize("day_offset", [1, 3])
def test_future_record_date_is_rejected(day_offset, monkeypatch):
    service, saved = _patch_memory_repositories(monkeypatch)
    fixed_now = datetime(2026, 11, 29, 12, tzinfo=UTC)

    class FrozenDateTime(datetime):
        @classmethod
        def now(cls, tz=None):
            return fixed_now if tz else fixed_now.replace(tzinfo=None)

    monkeypatch.setattr(service, "datetime", FrozenDateTime)

    with pytest.raises(ReglaNegocioError, match="no puede ser futura"):
        service.crear_registro_habito(8, fixed_now.date() + timedelta(days=day_offset))

    assert saved == []


def test_valid_record_date_is_accepted_with_memory_repositories(monkeypatch):
    service, saved = _patch_memory_repositories(monkeypatch)
    fixed_now = datetime(2026, 11, 29, 12, tzinfo=UTC)

    class FrozenDateTime(datetime):
        @classmethod
        def now(cls, tz=None):
            return fixed_now if tz else fixed_now.replace(tzinfo=None)

    monkeypatch.setattr(service, "datetime", FrozenDateTime)
    record = service.crear_registro_habito(8, fixed_now.date())

    assert record.fecha_registro == fixed_now.date()
    assert saved == [record]
