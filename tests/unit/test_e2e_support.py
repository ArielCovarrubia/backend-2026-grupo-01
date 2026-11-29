import pytest

from tests.e2e.support import e2e_required, skip_or_fail


def test_e2e_required_is_off_by_default(monkeypatch):
    monkeypatch.delenv("E2E_REQUIRED", raising=False)

    assert e2e_required() is False


@pytest.mark.parametrize("value", ["1", "true", "TRUE", "yes"])
def test_e2e_required_accepts_truthy_values(monkeypatch, value):
    monkeypatch.setenv("E2E_REQUIRED", value)

    assert e2e_required() is True


def test_skip_or_fail_skips_when_not_required(monkeypatch):
    monkeypatch.delenv("E2E_REQUIRED", raising=False)

    with pytest.raises(pytest.skip.Exception):
        skip_or_fail("API no disponible")


def test_skip_or_fail_fails_when_required(monkeypatch):
    monkeypatch.setenv("E2E_REQUIRED", "true")

    with pytest.raises(pytest.fail.Exception):
        skip_or_fail("API no disponible")
