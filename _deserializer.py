from datetime import datetime
from typing import Any


_DEFAULT_TRUE_VALUES = {"true", "True"}
_DEFAULT_FALSE_VALUES = {"false", "False"}


class Deserializer:
    def __init__(
        self,
        datetime_formats: list[str] | None = None,
        deserialize_bools: bool = False,
        true_values: set[str] | None = None,
        false_values: set[str] | None = None,
    ) -> None:
        self.datetime_formats = datetime_formats or []
        self.deserialize_bools = deserialize_bools
        self.true_values = true_values or _DEFAULT_TRUE_VALUES
        self.false_values = false_values or _DEFAULT_FALSE_VALUES

    def __call__(self, value: str, field_name: str | None = None) -> Any:
        if value is None:
            return None

        value = str(value).strip()
        if not value:
            return None

        if self.deserialize_bools:
            if value in self.true_values:
                return True

            if value in self.false_values:
                return False

        try:
            return int(value)
        except ValueError:
            pass

        try:
            return float(value)
        except ValueError:
            pass

        try:
            return datetime.fromisoformat(value)
        except ValueError:
            pass

        for datetime_format in self.datetime_formats:
            try:
                return datetime.strptime(value, datetime_format)
            except ValueError:
                continue

        return value
