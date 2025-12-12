import csv
from pathlib import Path
from typing import cast


from ._protocols import SerializerProtocol
from ._serializer import Serializer
from ._types import DictRow, ListRow, QuotingType


class CsvWriter:
    def __init__(
        self,
        encoding: str = "utf-8",
        delimiter: str = ",",
        quoting: QuotingType = csv.QUOTE_MINIMAL,
        strict: bool = False,
        serializer: SerializerProtocol | None = None,
    ) -> None:
        self.encoding = encoding
        self.delimiter = delimiter
        self.quoting: QuotingType = quoting
        self.strict = strict
        self.serializer = serializer or Serializer()

    def _write_empty_file(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("", encoding=self.encoding)


    def _write_header(
        self,
        path: Path,
        header: list[str],
    ) -> None:
        with path.open("w", newline="", encoding=self.encoding) as file:
            writer = csv.writer(file, delimiter=self.delimiter, quoting=self.quoting)
            writer.writerow(header)

    def _write_dict_rows(
        self,
        path: Path,
        rows: list[DictRow],
        *,
        header: list[str] | None = None,
    ) -> None:
        if header is None:
            if not rows:
                raise ValueError("Cannot infer header, no rows provided.")

            header = list(rows[0].keys())

        with path.open("w", newline="", encoding=self.encoding) as file:
            writer = csv.DictWriter(
                file, fieldnames=header, delimiter=self.delimiter, quoting=self.quoting
            )
            writer.writeheader()

            for row in rows:
                serialized_row = {
                    name: self.serializer(value, name) for name, value in row.items()
                }
                writer.writerow(serialized_row)

    def _write_list_rows(
        self,
        path: Path,
        rows: list[ListRow],
        *,
        header: list[str] | None = None,
    ) -> None:
        with path.open("w", newline="", encoding=self.encoding) as f:
            writer = csv.writer(f, delimiter=self.delimiter, quoting=self.quoting)

            if header:
                writer.writerow(header)

            for row in rows:
                serialized_row = [self.serializer(value, None) for value in row]
                writer.writerow(serialized_row)

    def write(
        self,
        path: str | Path,
        rows: list[ListRow] | list[DictRow],
        *,
        header: list[str] | None = None,
    ) -> None:
        path = Path(path)

        if not rows:
            if self.strict and not header:
                raise ValueError("No rows and no header provided; nothing to write.")

            if header:
                self._write_header(
                    path,
                    header,
                )
            else:
                self._write_empty_file(path)
            return

        first_row = rows[0]

        if isinstance(first_row, dict):
            dict_rows = cast(list[DictRow], rows)
            self._write_dict_rows(
                path,
                dict_rows,
                header=header,
            )
        else:
            list_rows = cast(list[ListRow], rows)
            self._write_list_rows(
                path,
                list_rows,
                header=header,
            )


def write_csv_file(
    path: str | Path,
    rows: list[ListRow] | list[DictRow],
    *,
    header: list[str] | None = None,
    encoding: str = "utf-8",
    delimiter: str = ",",
    quoting: QuotingType = csv.QUOTE_MINIMAL,
    strict: bool = False,
    serializer: SerializerProtocol | None = None,
) -> None:
    writer = CsvWriter(
        encoding=encoding,
        delimiter=delimiter,
        quoting=quoting,
        strict=strict,
        serializer=serializer,
    )
    writer.write(path, rows, header=header)
