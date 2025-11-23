from application.ports.user_repository_port import UserRepositoryPort
from domain.aggregates.user import User
from domain.value_objects import EmailAddress, UserId

class UserRepositorySQL(UserRepositoryPort):
    def get_by_email(self, email: EmailAddress) -> User | None:
        return super().get_by_email(email)
    
    def get_by_id(self, user_id: UserId) -> User:
        return super().get_by_id(user_id)
    
