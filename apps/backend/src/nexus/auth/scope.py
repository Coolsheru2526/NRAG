from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True, slots=True)
class OwnerScope:
    user_id: UUID
    workspace_id: UUID

    def key(self) -> str:
        return f"{self.workspace_id}:{self.user_id}"

    def require(self, user_id: UUID, workspace_id: UUID) -> None:
        if user_id != self.user_id or workspace_id != self.workspace_id:
            raise PermissionError("owner scope mismatch")
