"""Модель списка техники для использования в QML."""

from PySide6.QtCore import (
    QAbstractListModel,
    QByteArray,
    QModelIndex,
    QObject,
    Qt,
    Slot,
)

from domain.equipment import Equipment
from services.equipment_service import EquipmentService


class EquipmentModel(QAbstractListModel):
    """Предоставляет QML список объектов техники."""

    ID_ROLE = int(Qt.ItemDataRole.UserRole) + 1
    NAME_ROLE = ID_ROLE + 1
    CATEGORY_ROLE = ID_ROLE + 2
    INVENTORY_NUMBER_ROLE = ID_ROLE + 3
    YEAR_ROLE = ID_ROLE + 4
    STATUS_ROLE = ID_ROLE + 5
    LOCATION_ROLE = ID_ROLE + 6
    RESPONSIBLE_ROLE = ID_ROLE + 7
    CURRENT_HOURS_ROLE = ID_ROLE + 8
    CONDITION_ROLE = ID_ROLE + 9
    SERVICE_INTERVAL_ROLE = ID_ROLE + 10
    ACTIVE_ROLE = ID_ROLE + 11

    ROLE_NAMES = {
        ID_ROLE: QByteArray(b"equipmentId"),
        NAME_ROLE: QByteArray(b"name"),
        CATEGORY_ROLE: QByteArray(b"category"),
        INVENTORY_NUMBER_ROLE: QByteArray(b"inventoryNumber"),
        YEAR_ROLE: QByteArray(b"year"),
        STATUS_ROLE: QByteArray(b"status"),
        LOCATION_ROLE: QByteArray(b"location"),
        RESPONSIBLE_ROLE: QByteArray(b"responsible"),
        CURRENT_HOURS_ROLE: QByteArray(b"currentHours"),
        CONDITION_ROLE: QByteArray(b"condition"),
        SERVICE_INTERVAL_ROLE: QByteArray(b"serviceInterval"),
        ACTIVE_ROLE: QByteArray(b"active"),
    }

    ROLE_ATTRIBUTES = {
        ID_ROLE: "id",
        NAME_ROLE: "name",
        CATEGORY_ROLE: "category",
        INVENTORY_NUMBER_ROLE: "inventory_number",
        YEAR_ROLE: "year",
        STATUS_ROLE: "status",
        LOCATION_ROLE: "location",
        RESPONSIBLE_ROLE: "responsible",
        CURRENT_HOURS_ROLE: "current_hours",
        CONDITION_ROLE: "condition",
        SERVICE_INTERVAL_ROLE: "service_interval",
        ACTIVE_ROLE: "active",
    }

    def __init__(
        self,
        service: EquipmentService,
        parent: QObject | None = None,
    ):
        super().__init__(parent)
        self.service = service
        self._items: list[Equipment] = []
        self._filters = ("", None, None, False, None)
        self.reload()

    def roleNames(self) -> dict[int, QByteArray]:
        """Связать номера ролей с именами, используемыми в QML."""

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
            return item.name

        attribute = self.ROLE_ATTRIBUTES.get(role)
        if attribute is None:
            return None

        value = getattr(item, attribute)
        return 0 if attribute == "id" and value is None else value

    def reload(
            self,
            search: str = "",
            category: str | None = None,
            status: str | None = None,
            active_only: bool = False,
            active_filter: bool | None = None,
    ) -> None:
        """Заново получить список техники из сервиса."""

        self._filters = (search, category, status, active_only, active_filter)
        items = self.service.get_all(
            search=search,
            category=category,
            status=status,
            active_only=active_only,
            active_filter=active_filter,
        )

        self.beginResetModel()
        self._items = items
        self.endResetModel()

    @Slot()
    def refresh(self) -> None:
        """Обновить модель, сохранив текущие фильтры."""

        self.reload(*self._filters)

    @Slot(int, result="QVariantMap")
    def get(self, row: int) -> dict[str, object]:
        """Вернуть полные данные строки для формы редактирования."""

        if not 0 <= row < len(self._items):
            return {}

        item = self._items[row]
        return {
            "id": item.id or 0,
            "name": item.name,
            "category": item.category,
            "inventoryNumber": item.inventory_number,
            "year": item.year,
            "status": item.status,
            "location": item.location,
            "responsible": item.responsible,
            "currentHours": item.current_hours,
            "condition": item.condition,
            "serviceInterval": item.service_interval,
            "active": item.active,
        }
