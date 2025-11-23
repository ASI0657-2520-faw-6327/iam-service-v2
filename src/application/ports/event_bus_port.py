from abc import ABC, abstractmethod
from typing import Iterable
from domain.events.domain_event import DomainEvent

class EventBusPort(ABC):
    @abstractmethod
    def publish(self, event: DomainEvent) -> None:
        raise NotImplementedError()

    @abstractmethod
    def publish_many(self, events: Iterable[DomainEvent]) -> None:
        raise NotImplementedError()
