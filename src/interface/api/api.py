
from __future__ import annotations

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session

from application.commands.assign_role_cmd import AssignRoleCommand
from application.use_cases.assign_role_uc import AssignRoleUseCase
from domain.value_objects.role import Role
from infrastructure.adapters.__pycache__.gmail_sender_adapter import GmailEmailSenderAdapter
from infrastructure.database.session import SessionFactory 

# Repositorio
from infrastructure.database.adapters.user_repository_sql import UserRepositorySQL


# Ports (interfaces)
from application.ports.user_repository_port import UserRepositoryPort
from application.ports.password_hasher_port import PasswordHasherPort
from application.ports.email_sender_port import EmailSenderPort
from application.ports.event_bus_port import EventBusPort
from application.ports.token_provider_port import TokenProviderPort

# Use Cases
from application.use_cases.register_user_uc import RegisterUserUseCase
from application.use_cases.confirm_email_uc import ConfirmEmailUseCase
from application.use_cases.login_user_uc import LoginUseCase

# Commands
from application.commands.register_user_cmd import RegisterUserCommand
from application.commands.confirm_email_cmd import ConfirmEmailCommand
from application.commands.login_cmd import LoginCommand

# Adaptadores de infraestructura
from infrastructure.adapters.password_hasher_adapter import BcryptPasswordHasherAdapter


from infrastructure.adapters.email_sender_adapter import MailhogEmailSenderAdapter

from infrastructure.adapters.event_bus_adapter import RabbitMQEventBusAdapter
from infrastructure.adapters.token_provider_adapter import JwtTokenProviderAdapter
from interface.api.dto import AssignRoleRequest, AssignRoleResponse

# Si tienes settings centralizados, mejor importarlos:
# from core.settings import settings


router = APIRouter(prefix="/users", tags=["users"])


# ==============================
# Pydantic models (requests/responses)
# ==============================

class RegisterUserRequest(BaseModel):
    email: EmailStr
    password: str


class RegisterUserResponse(BaseModel):
    user_id: str


class ConfirmEmailRequest(BaseModel):
    email: EmailStr
    confirmation_code: str


class ConfirmEmailResponse(BaseModel):
    email: EmailStr
    confirmed: bool


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class LoginResponse(BaseModel):
    access_token: str
    refresh_token: str


# ==============================
# Helpers para construir use cases
# ==============================

def build_register_user_use_case(session: Session) -> RegisterUserUseCase:
    user_repository: UserRepositoryPort = UserRepositorySQL(session=session)
    password_hasher: PasswordHasherPort = BcryptPasswordHasherAdapter()

    # Para dev, usamos Mailhog (SMTP en Docker)
    email_sender: EmailSenderPort = GmailEmailSenderAdapter(
        username="andersong.v3105@gmail.com",
        password="twvfououbywuyitg",
        from_name="Nango Iam Service"
    )

    # Event bus real con RabbitMQ
    event_bus: EventBusPort = RabbitMQEventBusAdapter(
        host="localhost",
        port=5672,
        username="iam_user",
        password="iam_password",
    )

    return RegisterUserUseCase(
        user_repository=user_repository,
        password_hasher=password_hasher,
        email_sender=email_sender
    )


def build_confirm_email_use_case(session: Session) -> ConfirmEmailUseCase:
    user_repository: UserRepositoryPort = UserRepositorySQL(session=session)

    event_bus: EventBusPort = RabbitMQEventBusAdapter(
        host="localhost",
        port=5672,
        username="iam_user",
        password="iam_password",
    )

    return ConfirmEmailUseCase(
        user_repository=user_repository
    )



def build_login_use_case(session: Session) -> LoginUseCase:
    user_repository: UserRepositoryPort = UserRepositorySQL(session=session)
    password_hasher: PasswordHasherPort = BcryptPasswordHasherAdapter()

    token_provider: TokenProviderPort = JwtTokenProviderAdapter(
        private_key="""-----BEGIN PRIVATE KEY-----
MIIEvQIBADANBgkqhkiG9w0BAQEFAASCBKcwggSjAgEAAoIBAQCdW6rqXnh1Svt0
4Cr0xKz4qtQ0n7C2dAidkpwxR/saksHTMFQ05o6dqW9RfITm89C88SF6FcISW/Rk
39wZS5ffvV28nEjT+TJ+rE0vJ51wSoKKv/mxJk7nq7+ZBE/LQeGanJgk3Jm6AygJ
842x9EQCF1SagvCn2RDUy9u4hiqWHO3jw5v8Jcsgs5XZVK1jJptQFmZbrThebFez
sOYqpc6cnneCcoCJ2haHCkwNP729CPqMpUlj/gAySFcjfS0NiouKdKqPjOU9+Ax4
3p+OcPqNWDodsM+dsNZRcfJWW+lMGgRcTaODMcEQ7JMttnctCrycn/30Hgxm7RuG
m2zKSIanAgMBAAECggEADImAqRKky0eRmELB+WVwGJHXvWeZtzewdgl3y09eWMQn
kDFyDBLweuxEc7wVhKcZUuxtS+JO55KO+riBOzy0GX3naX8UKFta5A/LSH4CA6/U
DcT02mHgeIHNDp5y0xFpLZ3bW1h+IP1eY8iVWf/JqVb9hR/4l47qUeH6HA4Id5Qv
cg28oeTjl5yVw1DP7aPUstRh+TZ/bLE2z4iHrygiWniJwHJ/LhdQKQ4cQt+8ygUn
/l4uSQIBiusEPMChooTtobJEDCsCYCYp6p2FmkoEoaNTYWMakKPj7BmmI39KgrKZ
rTKwehZxvAUu3nzStchwXkjQOfrq74yOPLUs+Q04UQKBgQDUEE3QmvbWnF6QBJjf
bd6eyk+ATByHwVIvqw3Mp8F2bD4vZgtEZlEn/E3wwwmF5DUqxqJYOQrsXvY92Diu
95zdHM60ugvMXL3rBh9aFfnTiVBBbqjcoOJy3aNrqBHsK42O5DStDpChZZaBfgeQ
28uLM2fvHyalO9AiBfa1WPQG9wKBgQC99dHicN8QiVMEzmfCK1JprPiMmruVLFSy
G+/9T54WN3EDi8IgbwOQK1zocUNAag0ZqFdJjl04gI71oy5pMTvl8kx43V7ZVOgn
DFrmdqU+H/Roh+IHP6h8mq64PbMUfVQuSk/XTya739lrsYMoLm37ncSlNgjvRZz/
Uu3VQ98h0QKBgAfdvvUw+l0FmeBfu0f2bF6ZhI9uw1Qp0KGiB7YCtwNsinX5pAta
fEIucrmukmjcCTjX+2eoXgZck2fB4IBlAPWWvvgnOo7PFeBk7r7Jt+Wn30k+EJd2
hE/cdtZkep23E94sCuQseSLzgLy27xLphEhalM1i620Ppe3NKNSbQxoLAoGBAI07
tR7cuJx83UKXi8FroEx9lBZF/O2+FgKOjvIRPgJamiX+xQiEQWvxMZSIkW3U64SG
Cs/fjyOxQZkUCC+hsV0Xtw+t1xVS8YAGyZbL47O64mbNkJm/FK//+aN2DC1RuULp
cU8txCivF+HgCxnW22LWPBxxflcXtNCIgdesLLvhAoGAWASVPZFIyzMcVNw20gqO
JiO6ma3sYHmH59O2UiTa6lZ5Dhn1YgJC0ucUrlyjHk/CdR7C+xWSuuBZSUICcea8
9SD/Wq0iD08ilvlhD8Ev8waR5oz8KqlJI7ft/Kpr2rYZgeeNprPJZHRDGNKbxk7I
p0t7pdDjG/Mr1xE6A4FB6Qw=
-----END PRIVATE KEY-----""",

        public_key="""-----BEGIN PUBLIC KEY-----
MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEAnVuq6l54dUr7dOAq9MSs
+KrUNJ+wtnQInZKcMUf7GpLB0zBUNOaOnalvUXyE5vPQvPEhehXCElv0ZN/cGUuX
371dvJxI0/kyfqxNLyedcEqCir/5sSZO56u/mQRPy0HhmpyYJNyZugMoCfONsfRE
AhdUmoLwp9kQ1MvbuIYqlhzt48Ob/CXLILOV2VStYyabUBZmW604XmxXs7DmKqXO
nJ53gnKAidoWhwpMDT+9vQj6jKVJY/4AMkhXI30tDYqLinSqj4zlPfgMeN6fjnD6
jVg6HbDPnbDWUXHyVlvpTBoEXE2jgzHBEOyTLbZ3LQq8nJ/99B4MZu0bhptsykiG
pwIDAQAB
-----END PUBLIC KEY-----"""
    )


    return LoginUseCase(
        user_repository=user_repository,
        password_hasher=password_hasher,
        token_provider=token_provider,
    )

def build_assign_role_use_case(session: Session) -> AssignRoleUseCase:
    user_repository: UserRepositoryPort = UserRepositorySQL(session=session)

    return AssignRoleUseCase(
        user_repository=user_repository
    )



@router.post(
    "/register",
    response_model=RegisterUserResponse,
    status_code=status.HTTP_201_CREATED,
)
def register_user(body: RegisterUserRequest) -> RegisterUserResponse:
    """
    Registra un usuario nuevo.

    Usa el patrón:
        with SessionLocal.begin() as session:
            ...
    para garantizar que toda la operación es transaccional.
    """

    # SessionLocal = sessionmaker(engine)  -> ya está creado en infrastructure.database.session
    with SessionFactory.begin() as session:
        use_case = build_register_user_use_case(session)

        command = RegisterUserCommand(
            email=body.email,
            raw_password=body.password,
        )

        try:
            user_id_vo = use_case.execute(command)
        except ValueError as e:
            # El context manager de Session.begin() hará rollback.
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(e),
            ) from e

        # Si no hay excepción, al salir del with se hace commit automático.
        return RegisterUserResponse(user_id=user_id_vo.value)


@router.post(
    "/confirm-email",
    response_model=ConfirmEmailResponse,
    status_code=status.HTTP_200_OK,
)
def confirm_email(body: ConfirmEmailRequest) -> ConfirmEmailResponse:
    """
    Confirma el email de un usuario.

    También usa SessionLocal.begin() para tener transacción por request.
    """

    with SessionFactory.begin() as session:
        use_case = build_confirm_email_use_case(session)

        command = ConfirmEmailCommand(
            user_email=body.email,
            confirmation_code=body.confirmation_code,
        )

        try:
            result_dto = use_case.execute(command)
            # asumo que tu use case devuelve algo como un DTO con email/confirmado,
            # si no, puedes usar body.email directamente.
        except ValueError as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(e),
            ) from e

        return ConfirmEmailResponse(
            email=body.email,
            confirmed=True,
        )


@router.post(
    "/login",
    response_model=LoginResponse,
    status_code=status.HTTP_200_OK,
)
def login(body: LoginRequest) -> LoginResponse:
    """
    Login de usuario.

    Aunque normalmente login no modifica la base de datos,
    mantenemos el mismo patrón de SessionLocal.begin().
    """

    with SessionFactory.begin() as session:
        use_case = build_login_use_case(session)

        command = LoginCommand(
            email=body.email,
            password=body.password,
        )

        try:
            result_dto = use_case.execute(command)
            # asumo que el use case devuelve algo tipo LoginResultDTO
            # con access_token y refresh_token.
        except ValueError as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(e),
            ) from e

        return LoginResponse(
            access_token=result_dto.access_token,
            refresh_token=result_dto.refresh_token,
        )


@router.post(
    "/{user_id}/roles",
    response_model=AssignRoleResponse,
    status_code=status.HTTP_200_OK,
)
def assign_role(user_id: str, body: AssignRoleRequest) -> AssignRoleResponse:
    """
    Asigna un rol (driver / student) a un usuario.
    """

    with SessionFactory.begin() as session:
        use_case = build_assign_role_use_case(session)

        command = AssignRoleCommand(
            user_id=user_id,
            role=Role(body.role), 
        )

        try:
            use_case.execute(command)
        except ValueError as e:
            # ej: rol inválido o usuario no encontrado
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(e),
            ) from e

        return AssignRoleResponse(
            user_id=user_id,
            role=body.role,
        )
