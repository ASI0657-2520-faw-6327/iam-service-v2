from abc import ABC, abstractmethod

from domain.value_objects.role import Role
from domain.value_objects.user_id import UserId


class TokenProviderPort(ABC):
    @abstractmethod
    def create_access_token(self, user_id: UserId, roles: set[Role]) -> str:
        raise NotImplementedError()

    @abstractmethod
    def create_refresh_token(self, user_id: UserId) -> str:
        raise NotImplementedError()
