from abc import ABC, abstractmethod

from domain.value_objects.email import EmailAddress


class EmailSenderPort(ABC):
    @abstractmethod
    def send_confirmation_email(self, to: EmailAddress, code: str) -> None:
        raise NotImplementedError()
