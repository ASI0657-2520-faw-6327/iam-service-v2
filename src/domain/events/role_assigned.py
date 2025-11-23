from dataclasses import dataclass

from domain.events.domain_event import DomainEvent
from domain.value_objects.user_id import UserId
from domain.value_objects.role import Role
@dataclass
class RoleAssigned(DomainEvent):
    user_id: UserId
    role: Role
