import os

import httpx
import pytest

from tests.e2e.support import skip_or_fail


@pytest.fixture(scope="session")
def e2e_base_url() -> str:
    return os.getenv("E2E_BASE_URL", "http://localhost:8000").rstrip("/")


@pytest.fixture(scope="session")
def mailpit_url() -> str:
    return os.getenv("MAILPIT_URL", "http://localhost:8025").rstrip("/")


@pytest.fixture
def api_client(e2e_base_url):
    with httpx.Client(base_url=e2e_base_url, timeout=10.0, follow_redirects=True) as client:
        try:
            health = client.get("/health")
        except httpx.HTTPError as exc:
            skip_or_fail(f"API E2E no disponible en {e2e_base_url}/health: {exc}")
        if health.status_code != 200:
            skip_or_fail(f"API E2E no está saludable: GET /health devolvió {health.status_code}.")
        yield client


@pytest.fixture
def mailpit_client(mailpit_url):
    with httpx.Client(base_url=mailpit_url, timeout=10.0) as client:
        try:
            response = client.get("/api/v1/info")
        except httpx.HTTPError as exc:
            skip_or_fail(f"Mailpit E2E no disponible en {mailpit_url}: {exc}")
        if response.status_code != 200:
            skip_or_fail(
                f"Mailpit API no disponible: /api/v1/info devolvió {response.status_code}."
            )
        yield client
