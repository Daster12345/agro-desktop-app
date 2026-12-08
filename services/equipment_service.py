"""Бизнес-логика работы с сельскохозяйственной техникой."""

from core.constants import (
    ALL_FILTER_VALUE,
    CURRENT_YEAR,
    EQUIPMENT_CATEGORIES,
    EQUIPMENT_STATUSES,
    MIN_EQUIPMENT_YEAR,
)
from domain.equipment import Equipment
from repositories.equipment_repository import EquipmentRepository


class EquipmentService:
    """Проверяет данные техники и вызывает репозиторий."""

    def __init__(self, repository: EquipmentRepository):
        self.repository = repository

    def create(self, equipment: Equipment) -> Equipment:
        """Проверить и добавить новую технику."""

        self._normalize_and_validate(equipment)
        self._check_inventory_number(equipment)
        return self.repository.add(equipment)

    def get_by_id(self, equipment_id: int) -> Equipment | None:
        """Получить технику по идентификатору."""

        return self.repository.get_by_id(equipment_id)

    def get_all(
            self,
            search: str = "",
            category: str | None = None,
            status: str | None = None,
            active_only: bool = True,
            active_filter: bool | None = None,
    ) -> list[Equipment]:
        """Получить технику с учётом поиска и фильтров."""

        if category == ALL_FILTER_VALUE:
            category = None
        if status == ALL_FILTER_VALUE:
            status = None

        return self.repository.get_all(
            search=search,
            category=category,
            status=status,
            active_only=active_only,
            active_filter=active_filter,
        )

    def update(self, equipment: Equipment) -> Equipment:
        """Проверить и обновить существующую технику."""

        if equipment.id is None:
            raise ValueError("Не указан идентификатор техники.")

        self._normalize_and_validate(equipment)
        self._check_inventory_number(equipment)

        if not self.repository.update(equipment):
            raise ValueError("Техника не найдена.")

        return equipment

    def delete(self, equipment_id: int) -> None:
        """Удалить технику вместе с её историей обслуживания."""

        if not self.repository.delete(equipment_id):
            raise ValueError("Техника не найдена.")

    def _check_inventory_number(self, equipment: Equipment) -> None:
        """Проверить уникальность инвентарного номера."""

        existing = self.repository.get_by_inventory_number(
            equipment.inventory_number
        )
        if existing is not None and existing.id != equipment.id:
            raise ValueError("Такой инвентарный номер уже используется.")

    @staticmethod
    def _normalize_and_validate(equipment: Equipment) -> None:
        """Убрать лишние пробелы и проверить поля техники."""

        equipment.name = equipment.name.strip()
        equipment.category = equipment.category.strip()
        equipment.inventory_number = equipment.inventory_number.strip().upper()
        equipment.status = equipment.status.strip()
        equipment.location = equipment.location.strip()
        equipment.responsible = equipment.responsible.strip()

        if not equipment.name:
            raise ValueError("Введите название техники.")
        if not equipment.inventory_number:
            raise ValueError("Введите инвентарный номер.")
        if equipment.category not in EQUIPMENT_CATEGORIES:
            raise ValueError("Выбрана неизвестная категория техники.")
        if equipment.status not in EQUIPMENT_STATUSES:
            raise ValueError("Выбрано неизвестное состояние техники.")
        if not MIN_EQUIPMENT_YEAR <= equipment.year <= CURRENT_YEAR:
            raise ValueError(
                f"Год выпуска должен быть от {MIN_EQUIPMENT_YEAR} "
                f"до {CURRENT_YEAR}."
            )
        if equipment.current_hours < 0:
            raise ValueError("Количество моточасов не может быть отрицательным.")
        if not 0 <= equipment.condition <= 100:
            raise ValueError("Состояние должно быть указано от 0 до 100 %.")
        if equipment.service_interval <= 0:
            raise ValueError("Интервал обслуживания должен быть больше нуля.")
