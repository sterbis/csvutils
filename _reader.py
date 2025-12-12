import csv
from pathlib import Path
from typing import Generator, Literal, overload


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
        lines: Generator[str, None, None],
        delimiter: str,
        header: list[str] | None = None,
    ) -> list[DictRow]:
        reader = csv.DictReader(lines, fieldnames=header, delimiter=delimiter)
        rows: list[DictRow] = []
        for row in reader:
            if self.deserialize:
                row = {
                    field_name: self.deserializer(value, field_name)
                    for field_name, value in row.items()
                }
            rows.append(row)

        return rows

    def _read_as_list(
        self,
        lines: Generator[str, None, None],
        delimiter: str,
    ) -> list[ListRow]:
        reader = csv.reader(lines, delimiter=delimiter)
        rows: list[ListRow] = []
        for row in reader:
            if self.deserialize:
                row = [self.deserializer(value, None) for value in row]
            rows.append(row)

        return rows

    def read(
        self,
        path: str | Path,
        *,
        header: list[str] | None = None,
    ) -> list[ListRow] | list[DictRow]:
        if self.strict and self.as_dict and self.skip_header and header is None:
            raise ValueError("Cannot skip file header without providing custom one.")

        path = Path(path)
        with path.open(newline="", encoding=self.encoding) as file:
            if self.delimiter is None:
                sample = file.read(1024)
                file.seek(0)
                delimiter = self._detect_delimiter(sample)
            else:
                delimiter = self.delimiter

            lines = (line for line in file if line.strip())
            if self.skip_header:
                try:
                    next(lines)
                except StopIteration:
                    return []

            if self.as_dict:
                return self._read_as_dict(
                    lines,
                    delimiter,
                    header=header,
                )
            else:
                return self._read_as_list(
                    lines,
                    delimiter,
                )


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
) -> list[DictRow]: ...


@overload
def read_csv_file(
    path: str | Path,
    *,
    header: list[str] | None = None,
    as_dict: Literal[False],
    encoding: str = "utf-8",
    delimiter: str | None = None,   
    skip_header: bool = False,
    strict: bool = False,
    deserialize: bool = True,
    deserializer: DeserializerProtocol | None = None,
) -> list[ListRow]: ...


@overload
def read_csv_file(
    path: str | Path,
    *,
    header: list[str] | None = None,
    encoding: str = "utf-8",
    delimiter: str | None = None,
    skip_header: bool = False,
    strict: bool = False,
    deserialize: bool = True,
    deserializer: DeserializerProtocol | None = None,
) -> list[ListRow]: ...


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
) -> list[ListRow] | list[DictRow]:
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
