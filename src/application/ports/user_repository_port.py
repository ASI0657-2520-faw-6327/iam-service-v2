from abc import ABC, abstractmethod

from domain.aggregates.user import User
from domain.value_objects.email import EmailAddress
from domain.value_objects.user_id import UserId


class UserRepositoryPort(ABC):
    @abstractmethod
    def get_by_id(self, user_id: UserId) -> User:
        raise NotImplementedError()

    @abstractmethod
    def get_by_email(self, email: EmailAddress) -> User | None:
        raise NotImplementedError()

    @abstractmethod
    def save(self, user: User) -> None:
        raise NotImplementedError()
