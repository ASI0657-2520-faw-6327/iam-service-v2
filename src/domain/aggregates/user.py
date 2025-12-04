from datetime import datetime
from datetime import timezone
from domain.aggregates.aggregate_root import AggregateRoot
from domain.events.email_confirmation_requested import EmailConfirmationRequested
from domain.events.email_confirmed import EmailConfirmed
from domain.events.user_registered import UserRegistered
from domain.events.role_assigned import RoleAssigned
from domain.value_objects.email import EmailAddress
from domain.value_objects.password_hash import PasswordHash
from domain.value_objects.role import Role
from domain.value_objects.user_id import UserId

"""
email_confirmation_code:
    Es el code unico para cada usuario nuevo para poder generar el link 
    y este usuario pueda entrar a ese link y luego el backend buscara
    por el code
"""
class User(AggregateRoot):
    def __init__(
        self,
        user_id: UserId,
        email: EmailAddress,
        password_hash: PasswordHash,
        email_confirmed: bool = False,
        roles: set[Role] | None = None,
        email_confirmation_code: str | None = None
    ) -> None:
        super().__init__()
        self.user_id = user_id
        self.email = email
        self.password_hash = password_hash
        self.email_confirmed = email_confirmed
        self.roles = roles or set()
        self.email_confirmation_code = email_confirmation_code

    @classmethod
    def register_new_user(
        cls, 
        user_id: UserId,
        email: EmailAddress,
        password_hash: PasswordHash,
        confirmation_code: str
    ) -> "User":
        user = cls(
            user_id = user_id,
            email = email,
            password_hash = password_hash,
            email_confirmed = False,
            roles = set(),
            email_confirmation_code = confirmation_code
        )

        user._record_event(
            UserRegistered(
                ocurred_on=datetime.utcnow(),
                user_id=user_id,
                email=email
            )
        )

        user._record_event(
            EmailConfirmationRequested(
                ocurred_on=datetime.utcnow(),
                user_id=user_id,
                email=email,
                confirmation_code=confirmation_code
            )
        )

        return user

    
    
    def confirm_email(self, confirmation_code: str) -> None:
        if self.email_confirmed:
            return
        
        if self.email_confirmation_code != confirmation_code:
            raise ValueError("Codigo de confirmacion invalido")

        self.email_confirmed = True
        self.email_confirmation_code = None
        
        self._record_event(
            EmailConfirmed(
                ocurred_on=datetime.utcnow(),
                user_id=self.user_id,
                email=self.email
            )
        )

    def assign_role(self, role: Role) -> None:
        if role in self.roles:
            return
        
        self.roles.add(role)

        self._record_event(
            RoleAssigned(
                ocurred_on=datetime.utcnow(),
                user_id=self.user_id,
                role=role
            )
        )


        



            


            
            







