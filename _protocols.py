from typing import Any, Protocol


class SerializerProtocol(Protocol):
    def __call__(self, value: Any, field_name: str | None = None) -> str:
        ...


class DeserializerProtocol(Protocol):
    def __call__(self, value: str, field_name: str | None = None) -> Any:
        ...
