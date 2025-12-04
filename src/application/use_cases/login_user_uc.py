from application.commands.login_cmd import LoginCommand
from application.dto.responses.login_user_response import LoginUserResponse
from application.ports.password_hasher_port import PasswordHasherPort
from application.ports.user_repository_port import UserRepositoryPort
from application.ports.token_provider_port import TokenProviderPort
from domain.value_objects.email import EmailAddress

class LoginUseCase:
    def __init__(
        self,
        user_repository: UserRepositoryPort,
        password_hasher: PasswordHasherPort,
        token_provider: TokenProviderPort
    ) -> None:
        self.user_repository = user_repository
        self.password_hasher = password_hasher
        self.token_provider = token_provider

    def execute(self, command: LoginCommand) -> LoginUserResponse:
        user = self.user_repository.get_by_email(
            EmailAddress(command.email)
        )
        
        if not user:
            raise ValueError("El usuario no existe")

        if not self.password_hasher.verity(
            raw_password=command.password,
            password_hash=user.password_hash
        ):
            raise ValueError("Credenciales Invalidas")

        if not user.email_confirmed:
            raise ValueError("Debes confirmar tu email antes de inciar sesion")

        access_token = self.token_provider.create_access_token(user.user_id,roles=user.roles)
        refresh_token = self.token_provider.create_refresh_token(user.user_id)

        return LoginUserResponse(
            user_id = user.user_id.value,
            access_token = access_token,
            refresh_token = refresh_token
        )

