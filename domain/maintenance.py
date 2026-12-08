"""Модель записи о техническом обслуживании."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Mapping


@dataclass(slots=True)
class MaintenanceRecord:
    """Данные одного обслуживания или ремонта техники."""

    equipment_id: int
    service_date: str
    service_type: str
    hours_at_service: int
    cost: float = 0.0
    description: str = ""
    id: int | None = None

    @classmethod
    def from_mapping(cls, data: Mapping[str, Any]) -> MaintenanceRecord:
        """Создать объект из строки SQLite или другого словаря."""

        values = dict(data)
        record_id = values.get("id")
        return cls(
            id=int(record_id) if record_id is not None else None,
            equipment_id=int(values["equipment_id"]),
            service_date=str(values["service_date"]),
            service_type=str(values["service_type"]),
            hours_at_service=int(values["hours_at_service"]),
            cost=float(values.get("cost", 0.0)),
            description=str(values.get("description", "")),
        )

    def to_dict(self) -> dict[str, Any]:
        """Преобразовать объект в словарь для передачи между слоями."""

        return asdict(self)
