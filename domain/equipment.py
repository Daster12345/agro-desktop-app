"""Модель одной единицы сельскохозяйственной техники."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Mapping

from core.constants import DEFAULT_SERVICE_INTERVAL


@dataclass(slots=True)
class Equipment:
    """Данные одной единицы техники без логики интерфейса и базы данных."""

    name: str
    category: str
    inventory_number: str
    year: int
    status: str
    location: str = ""
    responsible: str = ""
    current_hours: int = 0
    condition: int = 100
    service_interval: int = DEFAULT_SERVICE_INTERVAL
    active: bool = True
    id: int | None = None

    @classmethod
    def from_mapping(cls, data: Mapping[str, Any]) -> Equipment:
        """Создать объект из строки SQLite или другого словаря."""

        values = dict(data)
        equipment_id = values.get("id")
        return cls(
            id=int(equipment_id) if equipment_id is not None else None,
            name=str(values["name"]),
            category=str(values["category"]),
            inventory_number=str(values["inventory_number"]),
            year=int(values["year"]),
            status=str(values["status"]),
            location=str(values.get("location", "")),
            responsible=str(values.get("responsible", "")),
            current_hours=int(values.get("current_hours", 0)),
            condition=int(values.get("condition", 100)),
            service_interval=int(
                values.get("service_interval", DEFAULT_SERVICE_INTERVAL)
            ),
            active=bool(values.get("active", True)),
        )

    def to_dict(self) -> dict[str, Any]:
        """Преобразовать объект в словарь для передачи между слоями."""

        return asdict(self)
