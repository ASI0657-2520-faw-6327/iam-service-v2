from __future__ import annotations

import json
from datetime import date, datetime
from typing import Iterable

import pika

from application.ports.event_bus_port import EventBusPort
from domain.events.domain_event import DomainEvent


class RabbitMQEventBusAdapter(EventBusPort):
    def __init__(
        self,
        host: str,
        port: int,
        username: str,
        password: str,
        exchange_name: str = "domain_events",
        exchange_type: str = "topic",
    ) -> None:
        self._host = host
        self._port = port
        self._username = username
        self._password = password
        self._exchange_name = exchange_name
        self._exchange_type = exchange_type

        self._connection = self._create_connection()
        self._channel = self._connection.channel()
        self._declare_exchange()

    def _create_connection(self) -> pika.BlockingConnection:
        credentials = pika.PlainCredentials(self._username, self._password)
        params = pika.ConnectionParameters(
            host=self._host,
            port=self._port,
            credentials=credentials,
        )
        return pika.BlockingConnection(params)

    def _declare_exchange(self) -> None:
        self._channel.exchange_declare(
            exchange=self._exchange_name,
            exchange_type=self._exchange_type,
            durable=True,
        )

    def publish(self, event: DomainEvent) -> None:
        routing_key = type(event).__name__
        payload = self._serialize_event(event)

        body = json.dumps(payload).encode("utf-8")

        self._channel.basic_publish(
            exchange=self._exchange_name,
            routing_key=routing_key,
            body=body,
            properties=pika.BasicProperties(
                content_type="application/json",
                delivery_mode=2,  # persistente
            ),
        )

    def publish_many(self, events: Iterable[DomainEvent]) -> None:
        for event in events:
            self.publish(event)

    def _serialize_event(self, event: DomainEvent) -> dict:
        """
        Serializa el evento a dict, convirtiendo datetime/date a ISO 8601.
        """
        raw = event.__dict__.copy()
        data: dict[str, object] = {}

        for key, value in raw.items():
            if isinstance(value, (datetime, date)):
                data[key] = value.isoformat()
            else:
                data[key] = value

        data["event_type"] = type(event).__name__
        return data

    def close(self) -> None:
        if self._connection and self._connection.is_open:
            self._connection.close()

