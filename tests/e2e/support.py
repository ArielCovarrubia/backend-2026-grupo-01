import os

import pytest


def e2e_required() -> bool:
    """Indica si el entorno exige que los E2E se ejecuten (por ejemplo, en CI)."""
    return os.getenv("E2E_REQUIRED", "").strip().lower() in {"1", "true", "yes"}


def skip_or_fail(message: str) -> None:
    """Omite la prueba en local, pero la hace fallar si E2E_REQUIRED está activo."""
    if e2e_required():
        pytest.fail(message)
    pytest.skip(message)
