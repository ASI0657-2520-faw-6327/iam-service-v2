from application.commands.confirm_email_cmd import ConfirmEmailCommand
from application.ports.event_bus_port import EventBusPort
from application.ports.user_repository_port import UserRepositoryPort
from domain.value_objects.email import EmailAddress
from domain.value_objects.user_id import UserId


class ConfirmEmailUseCase:
    def __init__(
        self,
        user_repository: UserRepositoryPort,
        event_bus: EventBusPort | None = None
    ) -> None:
        self.user_repository = user_repository
        self.event_bus = event_bus

    def execute(self, command: ConfirmEmailCommand):
        user = self.user_repository.get_by_email(EmailAddress(command.user_email))

        if not user:
            raise ValueError("No se encontre el usuario")
        
        user.confirm_email(command.confirmation_code)

        self.user_repository.save(user)

        events = user.pull_events()

        if self.event_bus is not None:
            self.event_bus.publish_many(events)


        
