import csv
import io
from collections.abc import Iterator
from pathlib import Path
from typing import Literal, overload


from ._deserializer import Deserializer
from ._protocols import DeserializerProtocol
from ._types import DictRow, ListRow


class CsvReader:
    def __init__(
        self,
        *,
        as_dict: bool = False,
        encoding: str = "utf-8",
        delimiter: str | None = None,
        skip_header: bool = False,
        strict: bool = False,
        deserialize: bool = True,
        deserializer: DeserializerProtocol | None = None,
    ) -> None:
        self.as_dict = as_dict
        self.encoding = encoding
        self.delimiter = delimiter
        self.skip_header = skip_header
        self.strict = strict
        self.deserialize = deserialize
        self.deserializer = deserializer or Deserializer()

    @staticmethod
    def _detect_delimiter(sample: str) -> str:
        try:
            dialect = csv.Sniffer().sniff(sample)
            return dialect.delimiter
        except csv.Error:
            return ","

    def _read_as_dict(
        self,
        lines: Iterator[str],
        delimiter: str,
        header: list[str] | None = None,
    ) -> Iterator[DictRow]:
        reader = csv.DictReader(lines, fieldnames=header, delimiter=delimiter)
        for row in reader:
            if all(value in (None, "", " ") for value in row.values()):
                continue

            if self.deserialize:
                row = {
                    field_name: self.deserializer(value, field_name)
                    for field_name, value in row.items()
                }

            yield row

    def _read_as_list(
        self,
        lines: Iterator[str],
        delimiter: str,
    ) -> Iterator[ListRow]:
        reader = csv.reader(lines, delimiter=delimiter)
        for row in reader:
            if not row:
                continue

            if self.deserialize:
                row = [self.deserializer(value, None) for value in row]

            yield row

    def _read_from_lines(
        self,
        lines: Iterator[str],
        delimiter: str,
        header: list[str] | None = None,
    ) -> Iterator[ListRow] | Iterator[DictRow]:
        if self.as_dict and self.skip_header and header is None:
            raise ValueError("Cannot skip file header without providing custom one.")

        if self.skip_header:
            try:
                next(lines)
            except StopIteration:
                return iter([])

        if self.as_dict:
            return self._read_as_dict(lines, delimiter, header=header)
        else:
            return self._read_as_list(lines, delimiter)

    def read(
        self,
        path: str | Path,
        *,
        header: list[str] | None = None,
    ) -> Iterator[ListRow] | Iterator[DictRow]:
        path = Path(path)
        with path.open(newline="", encoding=self.encoding) as file:
            if self.delimiter is None:
                sample = file.read(1024)
                file.seek(0)
                delimiter = self._detect_delimiter(sample)
            else:
                delimiter = self.delimiter

            yield from self._read_from_lines(
                file,
                delimiter,
                header=header,
            )

    def read_from_text(
        self,
        text: str,
        *,
        header: list[str] | None = None,
    ) -> Iterator[ListRow] | Iterator[DictRow]:
        if self.delimiter is None:
            sample = text[:1024]
            delimiter = self._detect_delimiter(sample)
        else:
            delimiter = self.delimiter

        lines = io.StringIO(text)
        return self._read_from_lines(lines, delimiter, header=header)


@overload
def read_csv_file(
    path: str | Path,
    *,
    header: list[str] | None = None,
    as_dict: Literal[True],
    encoding: str = "utf-8",
    delimiter: str | None = None,
    skip_header: bool = False,
    strict: bool = False,
    deserialize: bool = True,
    deserializer: DeserializerProtocol | None = None,
) -> Iterator[DictRow]: ...


@overload
def read_csv_file(
    path: str | Path,
    *,
    header: list[str] | None = None,
    as_dict: Literal[False] = False,
    encoding: str = "utf-8",
    delimiter: str | None = None,
    skip_header: bool = False,
    strict: bool = False,
    deserialize: bool = True,
    deserializer: DeserializerProtocol | None = None,
) -> Iterator[ListRow]: ...


def read_csv_file(
    path: str | Path,
    *,
    header: list[str] | None = None,
    as_dict: bool = False,
    encoding: str = "utf-8",
    delimiter: str | None = None,
    skip_header: bool = False,
    strict: bool = False,
    deserialize: bool = True,
    deserializer: DeserializerProtocol | None = None,
) -> Iterator[ListRow] | Iterator[DictRow]:
    reader = CsvReader(
        as_dict=as_dict,
        encoding=encoding,
        delimiter=delimiter,
        skip_header=skip_header,
        strict=strict,
        deserialize=deserialize,
        deserializer=deserializer,
    )
    return reader.read(path, header=header)


@overload
def read_csv_text(
    text: str,
    *,
    header: list[str] | None = None,
    as_dict: Literal[True],
    encoding: str = "utf-8",
    delimiter: str | None = None,
    skip_header: bool = False,
    strict: bool = False,
    deserialize: bool = True,
    deserializer: DeserializerProtocol | None = None,
) -> Iterator[DictRow]: ...


@overload
def read_csv_text(
    text: str,
    *,
    header: list[str] | None = None,
    as_dict: Literal[False] = False,
    encoding: str = "utf-8",
    delimiter: str | None = None,
    skip_header: bool = False,
    strict: bool = False,
    deserialize: bool = True,
    deserializer: DeserializerProtocol | None = None,
) -> Iterator[ListRow]: ...


def read_csv_text(
    text: str,
    *,
    header: list[str] | None = None,
    as_dict: bool = False,
    encoding: str = "utf-8",
    delimiter: str | None = None,
    skip_header: bool = False,
    strict: bool = False,
    deserialize: bool = True,
    deserializer: DeserializerProtocol | None = None,
) -> Iterator[ListRow] | Iterator[DictRow]:
    reader = CsvReader(
        as_dict=as_dict,
        encoding=encoding,
        delimiter=delimiter,
        skip_header=skip_header,
        strict=strict,
        deserialize=deserialize,
        deserializer=deserializer,
    )
    return reader.read_from_text(text, header=header)
