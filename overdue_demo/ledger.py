"""Exercise the overdue rule on fictional records for the release demonstration."""

from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class Record:
    kind: str
    due: date


def delete_overdue(records: dict[str, Record], number: str, today: date) -> None:
    record = records[number]
    if record.due >= today:
        raise ValueError("未到期单据须保留")
    if record.kind not in {"TMP", "REG"}:
        raise ValueError(f"未支持的单据类型 {record.kind}")
    del records[number]
