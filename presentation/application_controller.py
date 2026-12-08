"""Контроллер, связывающий QML с сервисами приложения."""
import sqlite3

from pathlib import Path

from PySide6.QtCore import QObject, QUrl, Signal, Slot

from core.constants import CURRENT_YEAR, DEFAULT_SERVICE_INTERVAL
from domain.equipment import Equipment
from domain.maintenance import MaintenanceRecord
from presentation.equipment_model import EquipmentModel
from presentation.maintenance_model import MaintenanceModel
from services.analytics_service import AnalyticsService
from services.equipment_service import EquipmentService
from services.export_service import ExportService
from services.maintenance_service import MaintenanceService
from services.demo_data_service import DemoDataService


class ApplicationController(QObject):
    """Принимает команды интерфейса и сообщает результат пользователю."""

    messageRequested = Signal(str, str)
    dataChanged = Signal()

    def __init__(
        self,
        equipment_service: EquipmentService,
        maintenance_service: MaintenanceService,
        analytics_service: AnalyticsService,
        export_service: ExportService,
        equipment_model: EquipmentModel,
        maintenance_model: MaintenanceModel,
        demo_data_service: DemoDataService,
        parent: QObject | None = None,
    ):
        super().__init__(parent)
        self.equipment_service = equipment_service
        self.maintenance_service = maintenance_service
        self.analytics_service = analytics_service
        self.export_service = export_service
        self.equipment_model = equipment_model
        self.maintenance_model = maintenance_model
        self.demo_data_service = demo_data_service

    # Имена публичных слотов совпадают с вызовами в QML.
    # Это надёжнее, чем переименование через name= в PySide6 6.12.
    @Slot(str, str, str, str)
    def loadEquipment(
            self,
            search: str,
            category: str,
            status: str,
            activity: str,
    ) -> None:
        """Применить поиск и фильтры к списку техники."""

        active_filter = {
            "Активные": True,
            "Неактивные": False,
        }.get(activity)

        self.equipment_model.reload(
            search=search,
            category=category,
            status=status,
            active_only=False,
            active_filter=active_filter,
        )

    @Slot(int)
    def loadMaintenance(self, equipment_id: int) -> None:
        """Показать всю историю или ТО выбранной техники."""

        self.maintenance_model.reload(
            equipment_id if equipment_id > 0 else None
        )

    @Slot("QVariantMap", result=bool)
    def saveEquipment(self, data: dict) -> bool:
        """Создать или обновить технику из данных формы QML."""

        try:
            equipment_id = self._optional_id(data.get("id"))
            equipment = Equipment(
                id=equipment_id,
                name=str(data.get("name", "")),
                category=str(data.get("category", "")),
                inventory_number=str(data.get("inventoryNumber", "")),
                year=self._to_int(data.get("year"), CURRENT_YEAR),
                status=str(data.get("status", "")),
                location=str(data.get("location", "")),
                responsible=str(data.get("responsible", "")),
                current_hours=self._to_int(data.get("currentHours")),
                condition=self._to_int(data.get("condition"), 100),
                service_interval=self._to_int(
                    data.get("serviceInterval"),
                    DEFAULT_SERVICE_INTERVAL,
                ),
                active=bool(data.get("active", True)),
            )

            if equipment.id is None:
                self.equipment_service.create(equipment)
                text = "Техника успешно добавлена."
            else:
                self.equipment_service.update(equipment)
                text = "Данные техники обновлены."

            self.equipment_model.refresh()
            self.dataChanged.emit()
            self.messageRequested.emit("Сохранение", text)
            return True
        except (TypeError, ValueError) as error:
            self.messageRequested.emit("Ошибка", str(error))
            return False

    @Slot(int, result=bool)
    def deleteEquipment(self, equipment_id: int) -> bool:
        """Удалить технику и обновить модели."""

        try:
            self.equipment_service.delete(equipment_id)
            self.equipment_model.refresh()
            self.maintenance_model.reload()
            self.dataChanged.emit()
            self.messageRequested.emit("Удаление", "Техника удалена.")
            return True
        except ValueError as error:
            self.messageRequested.emit("Ошибка", str(error))
            return False

    @Slot("QVariantMap", result=bool)
    def saveMaintenance(self, data: dict) -> bool:
        """Создать или обновить обслуживание из данных формы QML."""

        try:
            record = MaintenanceRecord(
                id=self._optional_id(data.get("id")),
                equipment_id=self._to_int(data.get("equipmentId")),
                service_date=str(data.get("serviceDate", "")),
                service_type=str(data.get("serviceType", "")),
                hours_at_service=self._to_int(data.get("hoursAtService")),
                cost=self._to_float(data.get("cost")),
                description=str(data.get("description", "")),
            )

            if record.id is None:
                self.maintenance_service.create(record)
                text = "Обслуживание успешно добавлено."
            else:
                self.maintenance_service.update(record)
                text = "Запись обслуживания обновлена."

            self.maintenance_model.refresh()
            self.dataChanged.emit()
            self.messageRequested.emit("Сохранение", text)
            return True
        except (TypeError, ValueError) as error:
            self.messageRequested.emit("Ошибка", str(error))
            return False

    @Slot(int, result=bool)
    def deleteMaintenance(self, record_id: int) -> bool:
        """Удалить обслуживание и обновить модель."""

        try:
            self.maintenance_service.delete(record_id)
            self.maintenance_model.refresh()
            self.dataChanged.emit()
            self.messageRequested.emit("Удаление", "Запись обслуживания удалена.")
            return True
        except ValueError as error:
            self.messageRequested.emit("Ошибка", str(error))
            return False

    @Slot(result=bool)
    def loadDemoData(self) -> bool:
        """Заполнить пустую базу демонстрационными данными."""

        try:
            count = self.demo_data_service.load_if_empty()

            if count == 0:
                self.messageRequested.emit(
                    "Демоданные",
                    "В базе уже есть техника. Данные не изменены.",
                )
                return False

            self.equipment_model.refresh()
            self.maintenance_model.refresh()
            self.dataChanged.emit()
            self.messageRequested.emit(
                "Демоданные",
                f"Добавлено машин: {count}.",
            )
            return True
        except sqlite3.Error as error:
            self.messageRequested.emit("Ошибка загрузки", str(error))
            return False

    @Slot(result="QVariantMap")
    def dashboard(self) -> dict[str, int | float]:
        """Передать QML основные показатели."""

        return self.analytics_service.get_dashboard()

    @Slot(result="QVariantList")
    def reportEquipmentList(self) -> list[dict[str, object]]:
        """Передать странице отчёта все машины, включая неактивные."""

        return [
            {
                "id": item.id,
                "label": (
                    f"{item.name} ({item.inventory_number})"
                    + (" [неактивна]" if not item.active else "")
                ),
            }
            for item in self.equipment_service.get_all(active_only=False)
        ]

    @Slot(int, result="QVariantMap")
    def equipmentReport(self, equipment_id: int) -> dict[str, object]:
        """Передать QML отчёт по выбранной машине."""

        try:
            return self.analytics_service.get_equipment_report(equipment_id)
        except ValueError as error:
            self.messageRequested.emit("Ошибка отчёта", str(error))
            return {}

    @Slot(result="QVariantList")
    def serviceStatuses(self) -> list[dict[str, object]]:
        """Передать QML состояние сроков обслуживания."""

        return self.analytics_service.get_service_statuses()

    @Slot(result="QVariantList")
    def categoryStatistics(self) -> list[dict[str, object]]:
        """Передать QML статистику по категориям."""

        return self.analytics_service.get_category_statistics()

    @Slot(result="QVariantList")
    def monthlyCosts(self) -> list[dict[str, object]]:
        """Передать QML расходы по месяцам."""

        return self.analytics_service.get_monthly_costs()

    @Slot(str, result=bool)
    def exportData(self, directory: str) -> bool:
        """Экспортировать данные в папку, выбранную в QML."""

        try:
            if not directory:
                raise ValueError("Не выбрана папка для экспорта.")

            url = QUrl(directory)
            local_directory = url.toLocalFile() if url.isLocalFile() else directory
            files = self.export_service.export_all(Path(local_directory))
            export_directory = files["equipment"].parent
            self.messageRequested.emit(
                "Экспорт",
                f"Файлы сохранены в папке:\n{export_directory}",
            )
            return True
        except (OSError, ValueError) as error:
            self.messageRequested.emit("Ошибка экспорта", str(error))
            return False

    @staticmethod
    def _optional_id(value) -> int | None:
        """Преобразовать пустой идентификатор в None."""

        if value in (None, "", 0, "0"):
            return None
        return int(value)

    @staticmethod
    def _to_int(value, default: int = 0) -> int:
        """Преобразовать значение формы в целое число."""

        if value in (None, ""):
            return default
        return int(float(str(value).replace(",", ".")))

    @staticmethod
    def _to_float(value, default: float = 0.0) -> float:
        """Преобразовать значение формы в вещественное число."""

        if value in (None, ""):
            return default
        return float(str(value).replace(",", "."))
