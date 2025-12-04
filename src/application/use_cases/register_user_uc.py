from application.commands.register_user_cmd import RegisterUserCommand
from application.ports.email_sender_port import EmailSenderPort
from application.ports.event_bus_port import EventBusPort
from application.ports.password_hasher_port import PasswordHasherPort
from application.ports.user_repository_port import UserRepositoryPort
from domain.aggregates.user import User
from domain.value_objects.email import EmailAddress
from domain.value_objects.user_id import UserId
import uuid
import secrets

class RegisterUserUseCase:
    def __init__(
        self,
        user_repository: UserRepositoryPort,
        password_hasher: PasswordHasherPort,
        email_sender: EmailSenderPort,
        even_bus: EventBusPort | None = None
    ) -> None:
        self.user_repository = user_repository
        self.password_hasher = password_hasher
        self.email_sender = email_sender
        self.even_bus = even_bus

    def execute(self, command: RegisterUserCommand) -> UserId:
        email_vo = EmailAddress(command.email)

        existing = self.user_repository.get_by_email(email_vo)
        
        if existing is not None:
            raise ValueError("Ya existe el usuario con ese email")

        password_hash_vo = self.password_hasher.hash(command.raw_password)

        user_id_vo = UserId(str(uuid.uuid4()))
        confirmation_code = secrets.token_urlsafe(16)

        user = User.register_new_user(
            user_id=user_id_vo,
            email=email_vo,
            password_hash=password_hash_vo,
            confirmation_code=confirmation_code
        )


        self.user_repository.save(user)


        events = user.pull_events()
        
        if self.even_bus is not None:
            self.even_bus.publish_many(events)
        
        self.email_sender.send_confirmation_email(
            to=email_vo,
            code=confirmation_code
        )

        return user_id_vo



