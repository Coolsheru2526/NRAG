from dataclasses import dataclass
from uuid import UUID, uuid4

from nexus.auth.scope import OwnerScope


@dataclass(frozen=True)
class OwnerFixture:
    user_id: UUID
    workspace_id: UUID

    @property
    def scope(self) -> OwnerScope:
        return OwnerScope(self.user_id, self.workspace_id)


def two_owners() -> tuple[OwnerFixture, OwnerFixture]:
    return OwnerFixture(uuid4(), uuid4()), OwnerFixture(uuid4(), uuid4())
