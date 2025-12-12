from typing import Any, Literal, TypeAlias


QuotingType: TypeAlias = Literal[0, 1, 2, 3, 4, 5]
ListRow: TypeAlias = list[Any]
DictRow: TypeAlias = dict[str, Any]
