"""Бизнес-логика технического обслуживания."""

from datetime import date

from core.constants import MAINTENANCE_TYPES
from domain.maintenance import MaintenanceRecord
from repositories.equipment_repository import EquipmentRepository
from repositories.maintenance_repository import MaintenanceRepository


class MaintenanceService:
    """Проверяет и обрабатывает записи обслуживания техники."""

    def __init__(
        self,
        repository: MaintenanceRepository,
        equipment_repository: EquipmentRepository,
    ):
        self.repository = repository
        self.equipment_repository = equipment_repository

    def create(self, record: MaintenanceRecord) -> MaintenanceRecord:
        """Проверить и добавить запись обслуживания."""

        self._normalize_and_validate(record)
        self._check_equipment(record)
        return self.repository.add(record)

    def get_by_id(self, record_id: int) -> MaintenanceRecord | None:
        """Получить запись обслуживания по идентификатору."""

        return self.repository.get_by_id(record_id)

    def get_all(self) -> list[MaintenanceRecord]:
        """Получить всю историю обслуживания."""

        return self.repository.get_all()

    def get_for_equipment(
        self,
        equipment_id: int,
    ) -> list[MaintenanceRecord]:
        """Получить историю обслуживания выбранной техники."""

        if self.equipment_repository.get_by_id(equipment_id) is None:
            raise ValueError("Техника не найдена.")

        return self.repository.get_for_equipment(equipment_id)

    def get_latest_for_equipment(
        self,
        equipment_id: int,
    ) -> MaintenanceRecord | None:
        """Получить последнее обслуживание выбранной техники."""

        if self.equipment_repository.get_by_id(equipment_id) is None:
            raise ValueError("Техника не найдена.")

        return self.repository.get_latest_for_equipment(equipment_id)

    def update(self, record: MaintenanceRecord) -> MaintenanceRecord:
        """Проверить и обновить запись обслуживания."""

        if record.id is None:
            raise ValueError("Не указан идентификатор обслуживания.")

        self._normalize_and_validate(record)
        self._check_equipment(record)

        if not self.repository.update(record):
            raise ValueError("Запись обслуживания не найдена.")

        return record

    def delete(self, record_id: int) -> None:
        """Удалить запись обслуживания."""

        if not self.repository.delete(record_id):
            raise ValueError("Запись обслуживания не найдена.")

    def _check_equipment(self, record: MaintenanceRecord) -> None:
        """Проверить существование техники и показания моточасов."""

        equipment = self.equipment_repository.get_by_id(record.equipment_id)
        if equipment is None:
            raise ValueError("Техника не найдена.")
        if record.hours_at_service > equipment.current_hours:
            raise ValueError(
                "Моточасы обслуживания не могут превышать "
                "текущую наработку техники."
            )

    @staticmethod
    def _normalize_and_validate(record: MaintenanceRecord) -> None:
        """Убрать лишние пробелы и проверить поля обслуживания."""

        record.service_date = record.service_date.strip()
        record.service_type = record.service_type.strip()
        record.description = record.description.strip()

        try:
            parsed_date = date.fromisoformat(record.service_date)
        except ValueError as error:
            raise ValueError("Дата должна иметь формат ГГГГ-ММ-ДД.") from error

        if parsed_date > date.today():
            raise ValueError("Дата обслуживания не может быть в будущем.")
        if record.service_type not in MAINTENANCE_TYPES:
            raise ValueError("Выбран неизвестный вид обслуживания.")
        if record.hours_at_service < 0:
            raise ValueError("Количество моточасов не может быть отрицательным.")
        if record.cost < 0:
            raise ValueError("Стоимость обслуживания не может быть отрицательной.")

        record.service_date = parsed_date.isoformat()
