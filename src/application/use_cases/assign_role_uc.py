from application.commands.assign_role_cmd import AssignRoleCommand
from application.ports.event_bus_port import EventBusPort 
from application.ports.user_repository_port import UserRepositoryPort
from domain.value_objects.user_id import UserId


class AssignRoleUseCase:
    def __init__(
        self,
        user_repository: UserRepositoryPort,
        event_bus: EventBusPort | None = None
    ) -> None:

        self.user_repository = user_repository
        self.event_bus = event_bus

    def execute(self, command: AssignRoleCommand) -> None:
        user = self.user_repository.get_by_id(UserId(command.user_id))

        if not user:
            raise ValueError("No se encontro el usuario")

        user.assign_role(command.role)

        self.user_repository.save(user)
        
        if self.event_bus is not None:
            self.event_bus.publish_many(user.pull_events())




        
