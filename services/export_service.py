"""Экспорт данных приложения в CSV-файлы."""

import csv
from pathlib import Path

from repositories.equipment_repository import EquipmentRepository
from repositories.maintenance_repository import MaintenanceRepository


class ExportService:
    """Выгружает технику и обслуживание в формат CSV."""

    def __init__(
        self,
        equipment_repository: EquipmentRepository,
        maintenance_repository: MaintenanceRepository,
    ):
        self.equipment_repository = equipment_repository
        self.maintenance_repository = maintenance_repository

    def export_all(self, directory: str | Path) -> dict[str, Path]:
        """Создать в выбранной папке два CSV-файла."""

        directory = Path(directory)
        directory.mkdir(parents=True, exist_ok=True)

        return {
            "equipment": self.export_equipment(directory / "equipment.csv"),
            "maintenance": self.export_maintenance(
                directory / "maintenance.csv"
            ),
        }

    def export_equipment(self, path: str | Path) -> Path:
        """Экспортировать список техники."""

        path = self._prepare_path(path)
        equipment = self.equipment_repository.get_all(active_only=False)

        with path.open("w", encoding="utf-8-sig", newline="") as file:
            writer = csv.writer(file, delimiter=";")
            writer.writerow(
                (
                    "ID",
                    "Название",
                    "Категория",
                    "Инвентарный номер",
                    "Год выпуска",
                    "Статус",
                    "Местоположение",
                    "Ответственный",
                    "Моточасы",
                    "Состояние, %",
                    "Интервал ТО",
                    "Активна",
                )
            )

            for item in equipment:
                writer.writerow(
                    (
                        item.id,
                        item.name,
                        item.category,
                        item.inventory_number,
                        item.year,
                        item.status,
                        item.location,
                        item.responsible,
                        item.current_hours,
                        item.condition,
                        item.service_interval,
                        "Да" if item.active else "Нет",
                    )
                )

        return path

    def export_maintenance(self, path: str | Path) -> Path:
        """Экспортировать историю технического обслуживания."""

        path = self._prepare_path(path)
        equipment = {
            item.id: item
            for item in self.equipment_repository.get_all(active_only=False)
        }
        records = self.maintenance_repository.get_all()

        with path.open("w", encoding="utf-8-sig", newline="") as file:
            writer = csv.writer(file, delimiter=";")
            writer.writerow(
                (
                    "ID",
                    "ID техники",
                    "Название техники",
                    "Инвентарный номер",
                    "Дата",
                    "Вид обслуживания",
                    "Моточасы",
                    "Стоимость",
                    "Описание",
                )
            )

            for record in records:
                item = equipment.get(record.equipment_id)
                writer.writerow(
                    (
                        record.id,
                        record.equipment_id,
                        item.name if item else "Техника удалена",
                        item.inventory_number if item else "",
                        record.service_date,
                        record.service_type,
                        record.hours_at_service,
                        f"{record.cost:.2f}".replace(".", ","),
                        record.description,
                    )
                )

        return path

    @staticmethod
    def _prepare_path(path: str | Path) -> Path:
        """Подготовить папку и расширение экспортируемого файла."""

        path = Path(path)
        if path.suffix.lower() != ".csv":
            path = path.with_suffix(".csv")

        path.parent.mkdir(parents=True, exist_ok=True)
        return path
