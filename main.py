"""Точка запуска приложения учёта сельскохозяйственной техники."""

import os
import sys
from pathlib import Path

# Стиль задаётся до импорта PySide6.
os.environ["QT_QUICK_CONTROLS_STYLE"] = "Fusion"

from PySide6.QtCore import QUrl
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine

from core.constants import (
    ALL_FILTER_VALUE,
    CURRENT_YEAR,
    EQUIPMENT_CATEGORIES,
    EQUIPMENT_STATUSES,
    MAINTENANCE_TYPES,
    MIN_EQUIPMENT_YEAR,
)
from core.database import Database
from presentation.application_controller import ApplicationController
from presentation.equipment_model import EquipmentModel
from presentation.maintenance_model import MaintenanceModel
from repositories.equipment_repository import EquipmentRepository
from repositories.maintenance_repository import MaintenanceRepository
from services.analytics_service import AnalyticsService
from services.equipment_service import EquipmentService
from services.export_service import ExportService
from services.maintenance_service import MaintenanceService
from services.demo_data_service import DemoDataService


def main() -> int:
    """Собрать компоненты, загрузить QML и запустить приложение."""

    app = QGuiApplication(sys.argv)

    # База и репозитории.
    database = Database()
    database.initialize()
    demo_data_service = DemoDataService(database)
    equipment_repository = EquipmentRepository(database)
    maintenance_repository = MaintenanceRepository(database)

    # Сервисы с бизнес-логикой.
    equipment_service = EquipmentService(equipment_repository)
    maintenance_service = MaintenanceService(
        maintenance_repository,
        equipment_repository,
    )
    analytics_service = AnalyticsService(
        equipment_repository,
        maintenance_repository,
    )
    export_service = ExportService(
        equipment_repository,
        maintenance_repository,
    )

    # Модели списков для QML.
    equipment_model = EquipmentModel(equipment_service, app)
    maintenance_model = MaintenanceModel(
        maintenance_service,
        equipment_service,
        app,
    )

    # Контроллер принимает команды от интерфейса.
    controller = ApplicationController(
        equipment_service,
        maintenance_service,
        analytics_service,
        export_service,
        equipment_model,
        maintenance_model,
        demo_data_service,
        app,
    )

    engine = QQmlApplicationEngine(app)
    context = engine.rootContext()

    context.setContextProperty("appController", controller)
    context.setContextProperty("equipmentModel", equipment_model)
    context.setContextProperty("maintenanceModel", maintenance_model)
    context.setContextProperty(
        "equipmentCategories",
        list(EQUIPMENT_CATEGORIES),
    )
    context.setContextProperty(
        "equipmentStatuses",
        list(EQUIPMENT_STATUSES),
    )
    context.setContextProperty(
        "maintenanceTypes",
        list(MAINTENANCE_TYPES),
    )
    context.setContextProperty(
        "categoryFilters",
        [ALL_FILTER_VALUE, *EQUIPMENT_CATEGORIES],
    )
    context.setContextProperty(
        "statusFilters",
        [ALL_FILTER_VALUE, *EQUIPMENT_STATUSES],
    )
    context.setContextProperty("currentYear", CURRENT_YEAR)
    context.setContextProperty("minimumEquipmentYear", MIN_EQUIPMENT_YEAR)

    qml_file = Path(__file__).resolve().parent / "qml" / "Main.qml"
    if not qml_file.exists():
        print(f"Не найден файл интерфейса: {qml_file}")
        return -1

    engine.load(QUrl.fromLocalFile(str(qml_file)))
    if not engine.rootObjects():
        return -1

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
