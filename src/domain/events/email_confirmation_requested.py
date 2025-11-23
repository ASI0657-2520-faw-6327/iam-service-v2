from dataclasses import dataclass

from domain.events.domain_event import DomainEvent
from domain.value_objects.email import EmailAddress
from domain.value_objects.user_id import UserId

@dataclass
class EmailConfirmationRequested(DomainEvent):
    user_id: UserId
    email: EmailAddress
    confirmation_code: str
