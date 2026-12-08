"""Модель истории технического обслуживания для QML."""

from PySide6.QtCore import (
    QAbstractListModel,
    QByteArray,
    QModelIndex,
    QObject,
    Qt,
    Slot,
)

from services.equipment_service import EquipmentService
from services.maintenance_service import MaintenanceService


class MaintenanceModel(QAbstractListModel):
    """Предоставляет QML список выполненных обслуживаний."""

    ID_ROLE = int(Qt.ItemDataRole.UserRole) + 1
    EQUIPMENT_ID_ROLE = ID_ROLE + 1
    EQUIPMENT_NAME_ROLE = ID_ROLE + 2
    INVENTORY_NUMBER_ROLE = ID_ROLE + 3
    SERVICE_DATE_ROLE = ID_ROLE + 4
    SERVICE_TYPE_ROLE = ID_ROLE + 5
    HOURS_ROLE = ID_ROLE + 6
    COST_ROLE = ID_ROLE + 7
    DESCRIPTION_ROLE = ID_ROLE + 8

    ROLE_NAMES = {
        ID_ROLE: QByteArray(b"recordId"),
        EQUIPMENT_ID_ROLE: QByteArray(b"equipmentId"),
        EQUIPMENT_NAME_ROLE: QByteArray(b"equipmentName"),
        INVENTORY_NUMBER_ROLE: QByteArray(b"inventoryNumber"),
        SERVICE_DATE_ROLE: QByteArray(b"serviceDate"),
        SERVICE_TYPE_ROLE: QByteArray(b"serviceType"),
        HOURS_ROLE: QByteArray(b"hoursAtService"),
        COST_ROLE: QByteArray(b"cost"),
        DESCRIPTION_ROLE: QByteArray(b"description"),
    }

    ROLE_KEYS = {
        ID_ROLE: "recordId",
        EQUIPMENT_ID_ROLE: "equipmentId",
        EQUIPMENT_NAME_ROLE: "equipmentName",
        INVENTORY_NUMBER_ROLE: "inventoryNumber",
        SERVICE_DATE_ROLE: "serviceDate",
        SERVICE_TYPE_ROLE: "serviceType",
        HOURS_ROLE: "hoursAtService",
        COST_ROLE: "cost",
        DESCRIPTION_ROLE: "description",
    }

    def __init__(
        self,
        maintenance_service: MaintenanceService,
        equipment_service: EquipmentService,
        parent: QObject | None = None,
    ):
        super().__init__(parent)
        self.maintenance_service = maintenance_service
        self.equipment_service = equipment_service
        self._items: list[dict[str, object]] = []
        self._equipment_id: int | None = None
        self.reload()

    def roleNames(self) -> dict[int, QByteArray]:
        """Связать роли модели с именами в QML."""

        return self.ROLE_NAMES

    def rowCount(self, parent: QModelIndex = QModelIndex()) -> int:
        """Вернуть количество строк модели."""

        return 0 if parent.isValid() else len(self._items)

    def data(
        self,
        index: QModelIndex,
        role: int = int(Qt.ItemDataRole.DisplayRole),
    ):
        """Вернуть значение роли для выбранной строки."""

        if not index.isValid() or not 0 <= index.row() < len(self._items):
            return None

        item = self._items[index.row()]
        if role == int(Qt.ItemDataRole.DisplayRole):
            return item["serviceType"]

        role_key = self.ROLE_KEYS.get(role)
        if role_key is None:
            return None

        return item.get(role_key)

    def reload(self, equipment_id: int | None = None) -> None:
        """Получить всю историю или записи выбранной техники."""

        self._equipment_id = equipment_id
        if equipment_id is None:
            records = self.maintenance_service.get_all()
        else:
            records = self.maintenance_service.get_for_equipment(equipment_id)

        equipment = {
            item.id: item
            for item in self.equipment_service.get_all(active_only=False)
        }

        items = []
        for record in records:
            related = equipment.get(record.equipment_id)
            items.append(
                {
                    "recordId": record.id or 0,
                    "equipmentId": record.equipment_id,
                    "equipmentName": related.name if related else "Не найдена",
                    "inventoryNumber": (
                        related.inventory_number if related else ""
                    ),
                    "serviceDate": record.service_date,
                    "serviceType": record.service_type,
                    "hoursAtService": record.hours_at_service,
                    "cost": record.cost,
                    "description": record.description,
                }
            )

        self.beginResetModel()
        self._items = items
        self.endResetModel()

    @Slot()
    def refresh(self) -> None:
        """Обновить модель, сохранив выбранную технику."""

        self.reload(self._equipment_id)

    @Slot(int, result="QVariantMap")
    def get(self, row: int) -> dict[str, object]:
        """Вернуть данные строки для формы редактирования."""

        if not 0 <= row < len(self._items):
            return {}

        item = self._items[row]
        return {
            "id": item["recordId"],
            "equipmentId": item["equipmentId"],
            "equipmentName": item["equipmentName"],
            "inventoryNumber": item["inventoryNumber"],
            "serviceDate": item["serviceDate"],
            "serviceType": item["serviceType"],
            "hoursAtService": item["hoursAtService"],
            "cost": item["cost"],
            "description": item["description"],
        }
