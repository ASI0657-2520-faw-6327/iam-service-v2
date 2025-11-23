from abc import ABC, abstractmethod

from domain.value_objects.password_hash import PasswordHash


class PasswordHasherPort(ABC):
    @abstractmethod
    def hash(self, raw_password: str) -> PasswordHash:
        raise NotImplementedError()

    @abstractmethod
    def verity(self,raw_password: str, password_hash:PasswordHash) -> bool:
        raise NotImplementedError()
