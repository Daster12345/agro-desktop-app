"""Проверка расчётов аналитики по технике и обслуживанию."""

import unittest
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory

from core.constants import CURRENT_YEAR
from core.database import Database
from domain.equipment import Equipment
from domain.maintenance import MaintenanceRecord
from repositories.equipment_repository import EquipmentRepository
from repositories.maintenance_repository import MaintenanceRepository
from services.analytics_service import AnalyticsService
from services.equipment_service import EquipmentService
from services.maintenance_service import MaintenanceService


class TestAnalytics(unittest.TestCase):
    """Создаёт контрольные данные и сравнивает ожидаемые показатели."""

    def setUp(self):
        # Временная база не изменяет реальные данные приложения.
        self.temp_dir = TemporaryDirectory()
        database = Database(Path(self.temp_dir.name) / "analytics.db")
        database.initialize()

        equipment_repository = EquipmentRepository(database)
        maintenance_repository = MaintenanceRepository(database)
        equipment_service = EquipmentService(equipment_repository)
        maintenance_service = MaintenanceService(
            maintenance_repository,
            equipment_repository,
        )
        self.analytics_service = AnalyticsService(
            equipment_repository,
            maintenance_repository,
        )

        # ТО просрочено на 50 моточасов: 250 - 300 = -50.
        self.overdue = equipment_service.create(
            Equipment(
                name="МТЗ-82",
                category="Трактор",
                inventory_number="TR-001",
                year=CURRENT_YEAR - 6,
                status="Исправна",
                current_hours=300,
                service_interval=250,
            )
        )

        # Последнее ТО было на 250, следующее на 500, осталось 10 часов.
        self.soon = equipment_service.create(
            Equipment(
                name="ACROS 595",
                category="Комбайн",
                inventory_number="KB-001",
                year=CURRENT_YEAR - 4,
                status="Требует обслуживания",
                current_hours=490,
                service_interval=250,
            )
        )

        # До первого ТО осталось 150 моточасов.
        self.normal = equipment_service.create(
            Equipment(
                name="КамАЗ",
                category="Автомобиль",
                inventory_number="AV-001",
                year=CURRENT_YEAR - 7,
                status="Исправна",
                current_hours=100,
                service_interval=250,
            )
        )

        maintenance_service.create(
            MaintenanceRecord(
                equipment_id=self.soon.id,
                service_date=date.today().isoformat(),
                service_type="Плановое ТО",
                hours_at_service=250,
                cost=18500,
                description="Плановая замена масла и фильтров",
            )
        )

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_dashboard_values(self):
        """Сводная панель правильно считает технику, ТО и расходы."""

        dashboard = self.analytics_service.get_dashboard()

        self.assertEqual(dashboard["total_equipment"], 3)
        self.assertEqual(dashboard["active_equipment"], 3)
        self.assertEqual(dashboard["working"], 2)
        self.assertEqual(dashboard["needs_service"], 1)
        self.assertEqual(dashboard["overdue_service"], 1)
        self.assertEqual(dashboard["service_soon"], 1)
        self.assertEqual(dashboard["maintenance_operations"], 1)
        self.assertEqual(dashboard["total_maintenance_cost"], 18500)

    def test_service_statuses_and_order(self):
        """Сначала выводятся просроченные, затем скорые и обычные ТО."""

        statuses = self.analytics_service.get_service_statuses()

        self.assertEqual(
            [item["status"] for item in statuses],
            ["Просрочено", "Скоро", "В норме"],
        )
        self.assertEqual(
            [item["remaining_hours"] for item in statuses],
            [-50, 10, 150],
        )

    def test_category_statistics(self):
        """Количество техники группируется по категориям."""

        statistics = self.analytics_service.get_category_statistics()

        self.assertEqual(
            statistics,
            [
                {"category": "Автомобиль", "count": 1},
                {"category": "Комбайн", "count": 1},
                {"category": "Трактор", "count": 1},
            ],
        )

    def test_monthly_costs(self):
        """Стоимость обслуживания суммируется по месяцам."""

        costs = self.analytics_service.get_monthly_costs()

        self.assertEqual(
            costs,
            [
                {
                    "month": date.today().strftime("%Y-%m"),
                    "cost": 18500.0,
                }
            ],
        )


if __name__ == "__main__":
    unittest.main()
