"""Проверка правил валидации техники и технического обслуживания."""

import unittest
from datetime import date, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory

from core.constants import CURRENT_YEAR, MIN_EQUIPMENT_YEAR
from core.database import Database
from domain.equipment import Equipment
from domain.maintenance import MaintenanceRecord
from repositories.equipment_repository import EquipmentRepository
from repositories.maintenance_repository import MaintenanceRepository
from services.equipment_service import EquipmentService
from services.maintenance_service import MaintenanceService


class TestValidation(unittest.TestCase):
    """Проверяет правильные и ошибочные данные до записи в SQLite."""

    def setUp(self):
        # Каждый тест получает отдельную временную базу данных.
        self.temp_dir = TemporaryDirectory()
        database = Database(Path(self.temp_dir.name) / "validation.db")
        database.initialize()

        self.equipment_repository = EquipmentRepository(database)
        maintenance_repository = MaintenanceRepository(database)
        self.equipment_service = EquipmentService(self.equipment_repository)
        self.maintenance_service = MaintenanceService(
            maintenance_repository,
            self.equipment_repository,
        )

    def tearDown(self):
        # После теста временная папка и база удаляются автоматически.
        self.temp_dir.cleanup()

    def create_equipment(self, **changes) -> Equipment:
        """Создать корректную технику, при необходимости заменив поля."""

        data = {
            "name": "МТЗ-82",
            "category": "Трактор",
            "inventory_number": "TR-001",
            "year": CURRENT_YEAR - 5,
            "status": "Исправна",
            "current_hours": 1000,
            "condition": 85,
            "service_interval": 250,
        }
        data.update(changes)
        return self.equipment_service.create(Equipment(**data))

    def test_valid_equipment_is_normalized_and_saved(self):
        """Корректные данные сохраняются, а пробелы и регистр исправляются."""

        equipment = self.create_equipment(
            name="  МТЗ-82  ",
            inventory_number="  tr-001  ",
        )

        self.assertIsNotNone(equipment.id)
        self.assertEqual(equipment.name, "МТЗ-82")
        self.assertEqual(equipment.inventory_number, "TR-001")

    def test_invalid_equipment_values_are_rejected(self):
        """Недопустимые значения техники вызывают ValueError."""

        invalid_variants = (
            {"name": ""},
            {"year": MIN_EQUIPMENT_YEAR - 1},
            {"current_hours": -1},
            {"condition": 101},
            {"service_interval": 0},
        )

        for changes in invalid_variants:
            with self.subTest(changes=changes):
                with self.assertRaises(ValueError):
                    self.create_equipment(**changes)

    def test_inventory_number_must_be_unique(self):
        """Две единицы техники не могут иметь один инвентарный номер."""

        self.create_equipment(inventory_number="TR-001")

        with self.assertRaisesRegex(ValueError, "уже используется"):
            self.create_equipment(
                name="Другой трактор",
                inventory_number="tr-001",
            )

    def test_valid_maintenance_is_saved(self):
        """Корректная запись обслуживания сохраняется и нормализуется."""

        equipment = self.create_equipment()
        record = self.maintenance_service.create(
            MaintenanceRecord(
                equipment_id=equipment.id,
                service_date=date.today().isoformat(),
                service_type="Плановое ТО",
                hours_at_service=900,
                cost=12500.50,
                description="  Замена масла  ",
            )
        )

        self.assertIsNotNone(record.id)
        self.assertEqual(record.description, "Замена масла")
        self.assertEqual(record.cost, 12500.50)

    def test_invalid_maintenance_values_are_rejected(self):
        """Будущая дата, неверный вид, моточасы и цена не сохраняются."""

        equipment = self.create_equipment()
        tomorrow = (date.today() + timedelta(days=1)).isoformat()
        invalid_variants = (
            {"service_date": tomorrow},
            {"service_type": "Неизвестный вид"},
            {"hours_at_service": 1001},
            {"cost": -1},
        )

        for changes in invalid_variants:
            data = {
                "equipment_id": equipment.id,
                "service_date": date.today().isoformat(),
                "service_type": "Плановое ТО",
                "hours_at_service": 900,
                "cost": 1000,
            }
            data.update(changes)

            with self.subTest(changes=changes):
                with self.assertRaises(ValueError):
                    self.maintenance_service.create(MaintenanceRecord(**data))


if __name__ == "__main__":
    unittest.main()
