"""Проверки отчёта по одной машине."""

import unittest
from datetime import date, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory

from core.constants import CURRENT_YEAR
from core.database import Database
from domain.equipment import Equipment
from domain.maintenance import MaintenanceRecord
from repositories.equipment_repository import EquipmentRepository
from repositories.maintenance_repository import MaintenanceRepository
from services.analytics_service import AnalyticsService


class TestEquipmentReport(unittest.TestCase):
    def setUp(self):
        self.temp_dir = TemporaryDirectory()
        database = Database(Path(self.temp_dir.name) / "report.db")
        database.initialize()

        self.equipment_repository = EquipmentRepository(database)
        self.maintenance_repository = MaintenanceRepository(database)
        self.analytics_service = AnalyticsService(
            self.equipment_repository,
            self.maintenance_repository,
        )

        self.tractor = self.equipment_repository.add(
            Equipment(
                name="МТЗ-82",
                category="Трактор",
                inventory_number="REPORT-001",
                year=CURRENT_YEAR - 5,
                status="Исправна",
            )
        )
        self.combine = self.equipment_repository.add(
            Equipment(
                name="ACROS 595",
                category="Комбайн",
                inventory_number="REPORT-002",
                year=CURRENT_YEAR - 4,
                status="Исправна",
                active=False,
            )
        )

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_multiple_records_and_last_service(self):
        older = (date.today() - timedelta(days=10)).isoformat()
        latest = date.today().isoformat()
        self.maintenance_repository.add(
            MaintenanceRecord(
                equipment_id=self.tractor.id,
                service_date=older,
                service_type="Плановое ТО",
                hours_at_service=250,
                cost=1000.25,
            )
        )
        self.maintenance_repository.add(
            MaintenanceRecord(
                equipment_id=self.tractor.id,
                service_date=latest,
                service_type="Ремонт",
                hours_at_service=300,
                cost=500.50,
            )
        )
        self.maintenance_repository.add(
            MaintenanceRecord(
                equipment_id=self.combine.id,
                service_date=latest,
                service_type="Плановое ТО",
                hours_at_service=100,
                cost=9999,
            )
        )

        report = self.analytics_service.get_equipment_report(self.tractor.id)

        self.assertEqual(report["name"], "МТЗ-82")
        self.assertEqual(report["inventoryNumber"], "REPORT-001")
        self.assertEqual(report["maintenanceCount"], 2)
        self.assertEqual(report["totalCost"], 1500.75)
        self.assertEqual(report["lastMaintenanceDate"], latest)
        self.assertEqual(
            [item["serviceDate"] for item in report["history"]],
            [latest, older],
        )
        self.assertEqual(report["history"][0]["serviceType"], "Ремонт")

    def test_inactive_equipment_without_maintenance(self):
        report = self.analytics_service.get_equipment_report(self.combine.id)

        self.assertEqual(report["equipmentId"], self.combine.id)
        self.assertEqual(report["maintenanceCount"], 0)
        self.assertEqual(report["totalCost"], 0)
        self.assertEqual(report["lastMaintenanceDate"], "")
        self.assertEqual(report["history"], [])

    def test_unknown_equipment(self):
        with self.assertRaisesRegex(ValueError, "Техника не найдена"):
            self.analytics_service.get_equipment_report(999999)


if __name__ == "__main__":
    unittest.main()