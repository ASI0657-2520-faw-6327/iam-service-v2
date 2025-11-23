from dataclasses import dataclass
from domain.value_objects.role import Role


@dataclass
class AssignRoleCommand:
    user_id: str
    role: Role
