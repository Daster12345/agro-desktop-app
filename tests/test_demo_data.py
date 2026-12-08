"""Проверки загрузки демонстрационных данных."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from core.database import Database
from services.demo_data_service import DemoDataService


class DemoDataServiceTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.database = Database(Path(self.temp_dir.name) / "test.db")
        self.database.initialize()
        self.service = DemoDataService(self.database)

    def test_loads_equipment_and_maintenance(self):
        self.assertEqual(self.service.load_if_empty(), 10)

        with self.database.connection() as connection:
            equipment_count = connection.execute(
                "SELECT COUNT(*) FROM equipment"
            ).fetchone()[0]
            maintenance_count = connection.execute(
                "SELECT COUNT(*) FROM maintenance_records"
            ).fetchone()[0]

        self.assertEqual(equipment_count, 10)
        self.assertEqual(maintenance_count, 4)

    def test_second_load_does_not_create_duplicates(self):
        self.service.load_if_empty()

        self.assertEqual(self.service.load_if_empty(), 0)

        with self.database.connection() as connection:
            equipment_count = connection.execute(
                "SELECT COUNT(*) FROM equipment"
            ).fetchone()[0]

        self.assertEqual(equipment_count, 10)

    def test_existing_equipment_is_not_changed(self):
        with self.database.connection() as connection:
            connection.execute(
                """
                INSERT INTO equipment (
                    name, category, inventory_number, year, status
                )
                VALUES (?, ?, ?, ?, ?)
                """,
                ("Моя техника", "Трактор", "MY-001", 2020, "Исправна"),
            )

        self.assertEqual(self.service.load_if_empty(), 0)

        with self.database.connection() as connection:
            names = [
                row[0]
                for row in connection.execute("SELECT name FROM equipment")
            ]

        self.assertEqual(names, ["Моя техника"])


if __name__ == "__main__":
    unittest.main()