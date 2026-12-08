"""Операции с таблицей технического обслуживания."""

from core.database import Database
from domain.maintenance import MaintenanceRecord


class MaintenanceRepository:
    """Работает с историей обслуживания и ремонта техники."""

    def __init__(self, database: Database):
        self.database = database

    def add(self, record: MaintenanceRecord) -> MaintenanceRecord:
        """Добавить запись об обслуживании."""

        with self.database.connection() as connection:
            cursor = connection.execute(
                """
                INSERT INTO maintenance_records (
                    equipment_id,
                    service_date,
                    service_type,
                    hours_at_service,
                    cost,
                    description
                )
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    record.equipment_id,
                    record.service_date,
                    record.service_type,
                    record.hours_at_service,
                    record.cost,
                    record.description,
                ),
            )
            record.id = cursor.lastrowid

        return record

    def get_by_id(self, record_id: int) -> MaintenanceRecord | None:
        """Найти запись обслуживания по идентификатору."""

        with self.database.connection() as connection:
            row = connection.execute(
                "SELECT * FROM maintenance_records WHERE id = ?",
                (record_id,),
            ).fetchone()

        return MaintenanceRecord.from_mapping(row) if row is not None else None

    def get_all(self) -> list[MaintenanceRecord]:
        """Получить всю историю обслуживания."""

        with self.database.connection() as connection:
            rows = connection.execute(
                """
                SELECT *
                FROM maintenance_records
                ORDER BY service_date DESC, id DESC
                """
            ).fetchall()

        return [MaintenanceRecord.from_mapping(row) for row in rows]

    def get_for_equipment(self, equipment_id: int) -> list[MaintenanceRecord]:
        """Получить историю обслуживания выбранной техники."""

        with self.database.connection() as connection:
            rows = connection.execute(
                """
                SELECT *
                FROM maintenance_records
                WHERE equipment_id = ?
                ORDER BY service_date DESC, id DESC
                """,
                (equipment_id,),
            ).fetchall()

        return [MaintenanceRecord.from_mapping(row) for row in rows]

    def get_latest_for_equipment(
        self,
        equipment_id: int,
    ) -> MaintenanceRecord | None:
        """Получить последнее обслуживание выбранной техники."""

        with self.database.connection() as connection:
            row = connection.execute(
                """
                SELECT *
                FROM maintenance_records
                WHERE equipment_id = ?
                ORDER BY service_date DESC, id DESC
                LIMIT 1
                """,
                (equipment_id,),
            ).fetchone()

        return MaintenanceRecord.from_mapping(row) if row is not None else None

    def update(self, record: MaintenanceRecord) -> bool:
        """Обновить запись обслуживания."""

        if record.id is None:
            raise ValueError("Нельзя обновить обслуживание без идентификатора.")

        with self.database.connection() as connection:
            cursor = connection.execute(
                """
                UPDATE maintenance_records
                SET equipment_id = ?,
                    service_date = ?,
                    service_type = ?,
                    hours_at_service = ?,
                    cost = ?,
                    description = ?
                WHERE id = ?
                """,
                (
                    record.equipment_id,
                    record.service_date,
                    record.service_type,
                    record.hours_at_service,
                    record.cost,
                    record.description,
                    record.id,
                ),
            )

        return cursor.rowcount > 0

    def delete(self, record_id: int) -> bool:
        """Удалить запись обслуживания по идентификатору."""

        with self.database.connection() as connection:
            cursor = connection.execute(
                "DELETE FROM maintenance_records WHERE id = ?",
                (record_id,),
            )

        return cursor.rowcount > 0
