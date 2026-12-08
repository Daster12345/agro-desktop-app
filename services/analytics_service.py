"""Расчёт показателей для панели аналитики."""

from collections import Counter, defaultdict

from core.constants import SERVICE_WARNING_SHARE
from repositories.equipment_repository import EquipmentRepository
from repositories.maintenance_repository import MaintenanceRepository


class AnalyticsService:
    """Собирает статистику по технике и её обслуживанию."""

    def __init__(
        self,
        equipment_repository: EquipmentRepository,
        maintenance_repository: MaintenanceRepository,
    ):
        self.equipment_repository = equipment_repository
        self.maintenance_repository = maintenance_repository

    def get_dashboard(self) -> dict[str, int | float]:
        """Получить основные показатели приложения."""

        equipment = self.equipment_repository.get_all(active_only=False)
        maintenance = self.maintenance_repository.get_all()
        service_statuses = self.get_service_statuses()

        return {
            "total_equipment": len(equipment),
            "active_equipment": sum(item.active for item in equipment),
            "working": sum(item.status == "Исправна" for item in equipment),
            "needs_service": sum(
                item.status == "Требует обслуживания" for item in equipment
            ),
            "in_repair": sum(item.status == "В ремонте" for item in equipment),
            "written_off": sum(item.status == "Списана" for item in equipment),
            "overdue_service": sum(
                item["status"] == "Просрочено" for item in service_statuses
            ),
            "service_soon": sum(
                item["status"] == "Скоро" for item in service_statuses
            ),
            "maintenance_operations": len(maintenance),
            "total_maintenance_cost": round(
                sum(record.cost for record in maintenance),
                2,
            ),
        }

    def get_service_statuses(self) -> list[dict[str, object]]:
        """Рассчитать остаток моточасов до следующего ТО."""

        equipment = self.equipment_repository.get_all()
        records = self.maintenance_repository.get_all()

        # Репозиторий возвращает новые записи первыми.
        latest_records = {}
        for record in records:
            latest_records.setdefault(record.equipment_id, record)

        result = []
        for item in equipment:
            if item.status == "Списана":
                continue

            latest = latest_records.get(item.id)
            last_hours = latest.hours_at_service if latest else 0
            next_hours = last_hours + item.service_interval
            remaining = next_hours - item.current_hours
            warning_limit = max(
                1,
                round(item.service_interval * SERVICE_WARNING_SHARE),
            )

            if remaining <= 0:
                status = "Просрочено"
                priority = 0
            elif remaining <= warning_limit:
                status = "Скоро"
                priority = 1
            else:
                status = "В норме"
                priority = 2

            data = {
                "equipment_id": item.id,
                "name": item.name,
                "inventory_number": item.inventory_number,
                "current_hours": item.current_hours,
                "last_service_hours": last_hours,
                "next_service_hours": next_hours,
                "remaining_hours": remaining,
                "status": status,
            }
            result.append((priority, remaining, data))

        result.sort(key=lambda value: (value[0], value[1]))
        return [value[2] for value in result]

    def get_category_statistics(self) -> list[dict[str, object]]:
        """Посчитать количество техники в каждой категории."""

        equipment = self.equipment_repository.get_all(active_only=False)
        counts = Counter(item.category for item in equipment)

        return [
            {"category": category, "count": count}
            for category, count in sorted(counts.items())
        ]

    def get_monthly_costs(self) -> list[dict[str, object]]:
        """Сгруппировать расходы на обслуживание по месяцам."""

        costs: defaultdict[str, float] = defaultdict(float)
        for record in self.maintenance_repository.get_all():
            month = record.service_date[:7]
            costs[month] += record.cost

        return [
            {"month": month, "cost": round(cost, 2)}
            for month, cost in sorted(costs.items())
        ]

    def get_equipment_report(self, equipment_id: int) -> dict[str, object]:
        """Собрать отчёт по одной машине и её истории обслуживания."""

        equipment = self.equipment_repository.get_by_id(equipment_id)
        if equipment is None:
            raise ValueError("Техника не найдена.")

        records = self.maintenance_repository.get_for_equipment(equipment_id)
        return {
            "equipmentId": equipment.id,
            "name": equipment.name,
            "inventoryNumber": equipment.inventory_number,
            "maintenanceCount": len(records),
            "totalCost": round(sum(record.cost for record in records), 2),
            "lastMaintenanceDate": records[0].service_date if records else "",
            "history": [
                {
                    "id": record.id,
                    "serviceDate": record.service_date,
                    "serviceType": record.service_type,
                    "hoursAtService": record.hours_at_service,
                    "cost": record.cost,
                    "description": record.description,
                }
                for record in records
            ],
        }
