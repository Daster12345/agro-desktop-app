"""Общие справочники и ограничения приложения."""

from datetime import date


# Значения из этих списков будут использоваться в формах и при проверке данных.
EQUIPMENT_CATEGORIES: tuple[str, ...] = (
    "Трактор",
    "Комбайн",
    "Автомобиль",
    "Сеялка",
    "Опрыскиватель",
    "Культиватор",
    "Погрузчик",
    "Другое",
)

EQUIPMENT_STATUSES: tuple[str, ...] = (
    "Исправна",
    "Требует обслуживания",
    "В ремонте",
    "Списана",
)

MAINTENANCE_TYPES: tuple[str, ...] = (
    "Плановое ТО",
    "Диагностика",
    "Ремонт",
    "Замена расходных материалов",
    "Другое",
)

# Ограничения вынесены отдельно, чтобы не повторять числа в разных модулях.
MIN_EQUIPMENT_YEAR = 1950
CURRENT_YEAR = date.today().year
DEFAULT_SERVICE_INTERVAL = 250
SERVICE_WARNING_SHARE = 0.10

ALL_FILTER_VALUE = "Все"
DATABASE_NAME = "agro_service.db"
