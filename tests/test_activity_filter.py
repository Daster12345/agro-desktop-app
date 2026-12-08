"""Проверки фильтра активности техники."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from core.constants import CURRENT_YEAR
from core.database import Database
from domain.equipment import Equipment
from repositories.equipment_repository import EquipmentRepository
from services.equipment_service import EquipmentService


class TestActivityFilter(unittest.TestCase):
    def setUp(self):
        self.temp_dir = TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        database = Database(Path(self.temp_dir.name) / "activity.db")
        database.initialize()
        self.service = EquipmentService(EquipmentRepository(database))

        self.service.create(
            Equipment(
                name="МТЗ-82",
                category="Трактор",
                inventory_number="TR-001",
                year=CURRENT_YEAR - 5,
                status="Исправна",
                active=True,
            )
        )
        self.inactive_tractor = self.service.create(
            Equipment(
                name="К-744Р",
                category="Трактор",
                inventory_number="TR-002",
                year=CURRENT_YEAR - 6,
                status="В ремонте",
                active=False,
            )
        )
        self.service.create(
            Equipment(
                name="ACROS 595",
                category="Комбайн",
                inventory_number="KB-001",
                year=CURRENT_YEAR - 4,
                status="Исправна",
                active=False,
            )
        )

    def test_all_active_and_inactive(self):
        all_items = self.service.get_all(active_only=False)
        active_items = self.service.get_all(
            active_only=False, active_filter=True
        )
        inactive_items = self.service.get_all(
            active_only=False, active_filter=False
        )

        self.assertEqual(len(all_items), 3)
        self.assertEqual([item.name for item in active_items], ["МТЗ-82"])
        self.assertEqual(
            {item.name for item in inactive_items},
            {"К-744Р", "ACROS 595"},
        )

    def test_filter_works_with_search_category_and_status(self):
        items = self.service.get_all(
            search="744",
            category="Трактор",
            status="В ремонте",
            active_only=False,
            active_filter=False,
        )

        self.assertEqual([item.name for item in items], ["К-744Р"])
        self.assertEqual(
            self.service.get_all(
                search="744",
                active_only=False,
                active_filter=True,
            ),
            [],
        )

    def test_reactivated_equipment_moves_to_active(self):
        self.inactive_tractor.active = True
        self.service.update(self.inactive_tractor)

        active_names = {
            item.name
            for item in self.service.get_all(
                active_only=False, active_filter=True
            )
        }
        inactive_names = {
            item.name
            for item in self.service.get_all(
                active_only=False, active_filter=False
            )
        }

        self.assertIn("К-744Р", active_names)
        self.assertNotIn("К-744Р", inactive_names)

    def test_old_active_only_behavior_is_preserved(self):
        self.assertEqual(len(self.service.get_all()), 1)
        self.assertEqual(
            len(self.service.get_all(active_only=False)),
            3,
        )


if __name__ == "__main__":
    unittest.main()