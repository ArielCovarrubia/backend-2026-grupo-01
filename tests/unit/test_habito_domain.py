import pytest

from app.domain.exceptions import ReglaNegocioError
from app.domain.habito import EstadoHabito, Habito


def test_archived_habit_can_be_unarchived():
    habit = Habito(
        id=1,
        usuario_id=2,
        categoria_id=3,
        nombre="Walking",
        frecuencia_semanal=3,
        estado=EstadoHabito.ARCHIVADO,
    )

    habit.desarchivar()

    assert habit.estado is EstadoHabito.ACTIVO


def test_active_habit_cannot_be_unarchived():
    habit = Habito(
        id=1,
        usuario_id=2,
        categoria_id=3,
        nombre="Walking",
        frecuencia_semanal=3,
    )

    with pytest.raises(ReglaNegocioError):
        habit.desarchivar()

    assert habit.estado is EstadoHabito.ACTIVO
