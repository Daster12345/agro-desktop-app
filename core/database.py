"""Создание базы данных и управление подключениями SQLite."""

from contextlib import contextmanager
from pathlib import Path
import sqlite3
from typing import Iterator

from core.constants import DATABASE_NAME


class Database:
    """Предоставляет соединения с базой и создаёт необходимые таблицы."""

    def __init__(self, path: str | Path | None = None):
        # По умолчанию база хранится в папке data внутри проекта.
        if path is None:
            project_dir = Path(__file__).resolve().parent.parent
            path = project_dir / "data" / DATABASE_NAME

        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def connect(self) -> sqlite3.Connection:
        """Открыть настроенное соединение с SQLite."""

        connection = sqlite3.connect(self.path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    @contextmanager
    def connection(self) -> Iterator[sqlite3.Connection]:
        """Закрыть соединение автоматически и сохранить успешные изменения."""

        connection = self.connect()
        try:
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def initialize(self) -> None:
        """Создать таблицы при первом запуске приложения."""

        with self.connection() as connection:
            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS equipment (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    category TEXT NOT NULL,
                    inventory_number TEXT NOT NULL UNIQUE COLLATE NOCASE,
                    year INTEGER NOT NULL,
                    status TEXT NOT NULL,
                    location TEXT NOT NULL DEFAULT '',
                    responsible TEXT NOT NULL DEFAULT '',
                    current_hours INTEGER NOT NULL DEFAULT 0
                        CHECK (current_hours >= 0),
                    condition INTEGER NOT NULL DEFAULT 100
                        CHECK (condition BETWEEN 0 AND 100),
                    service_interval INTEGER NOT NULL DEFAULT 250
                        CHECK (service_interval > 0),
                    active INTEGER NOT NULL DEFAULT 1
                        CHECK (active IN (0, 1)),
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );

                CREATE TABLE IF NOT EXISTS maintenance_records (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    equipment_id INTEGER NOT NULL,
                    service_date TEXT NOT NULL,
                    service_type TEXT NOT NULL,
                    hours_at_service INTEGER NOT NULL
                        CHECK (hours_at_service >= 0),
                    cost REAL NOT NULL DEFAULT 0
                        CHECK (cost >= 0),
                    description TEXT NOT NULL DEFAULT '',
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (equipment_id)
                        REFERENCES equipment(id) ON DELETE CASCADE
                );

                CREATE INDEX IF NOT EXISTS idx_equipment_category
                    ON equipment(category);

                CREATE INDEX IF NOT EXISTS idx_equipment_status
                    ON equipment(status);

                CREATE INDEX IF NOT EXISTS idx_maintenance_equipment_date
                    ON maintenance_records(equipment_id, service_date DESC);
                """
            )
