from datetime import datetime
from enum import Enum
from typing import Any


from ._protocols import SerializerProtocol


class Serializer(SerializerProtocol):
    def __call__(self, value: Any, field_name: str | None = None) -> str:
        if value is None:
            return ""
        if isinstance(value, datetime):
            return value.isoformat()
        if isinstance(value, Enum):
            return value.value
        return str(value)
