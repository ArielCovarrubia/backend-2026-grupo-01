from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from app.presentation.dependencies import require_owner_or_admin


class MemoryResourceRepository:
    def __init__(self, resources):
        self.resources = resources

    def get(self, resource_id):
        return self.resources[resource_id]


def test_owner_can_access_own_resource_and_admin_can_access_foreign_resource():
    repository = MemoryResourceRepository(
        {1: SimpleNamespace(usuario_id=10), 2: SimpleNamespace(usuario_id=20)}
    )
    owner = SimpleNamespace(id=10, role="usuario")
    administrator = SimpleNamespace(id=99, role="admin")

    require_owner_or_admin(owner, repository.get(1).usuario_id)
    require_owner_or_admin(administrator, repository.get(2).usuario_id)


def test_user_cannot_access_another_users_resource():
    repository = MemoryResourceRepository({1: SimpleNamespace(usuario_id=20)})
    requester = SimpleNamespace(id=10, role="usuario")

    with pytest.raises(HTTPException) as error:
        require_owner_or_admin(requester, repository.get(1).usuario_id)

    assert error.value.status_code == 403
