"""Операции с таблицей сельскохозяйственной техники."""

from core.database import Database
from domain.equipment import Equipment


class EquipmentRepository:
    """Добавляет, читает, изменяет и удаляет технику в SQLite."""

    def __init__(self, database: Database):
        self.database = database

    def add(self, equipment: Equipment) -> Equipment:
        """Добавить технику и записать полученный идентификатор в объект."""

        with self.database.connection() as connection:
            cursor = connection.execute(
                """
                INSERT INTO equipment (
                    name,
                    category,
                    inventory_number,
                    year,
                    status,
                    location,
                    responsible,
                    current_hours,
                    condition,
                    service_interval,
                    active
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    equipment.name,
                    equipment.category,
                    equipment.inventory_number,
                    equipment.year,
                    equipment.status,
                    equipment.location,
                    equipment.responsible,
                    equipment.current_hours,
                    equipment.condition,
                    equipment.service_interval,
                    int(equipment.active),
                ),
            )
            equipment.id = cursor.lastrowid

        return equipment

    def get_by_id(self, equipment_id: int) -> Equipment | None:
        """Найти технику по идентификатору."""

        with self.database.connection() as connection:
            row = connection.execute(
                "SELECT * FROM equipment WHERE id = ?",
                (equipment_id,),
            ).fetchone()

        return Equipment.from_mapping(row) if row is not None else None

    def get_by_inventory_number(self, inventory_number: str) -> Equipment | None:
        """Найти технику по уникальному инвентарному номеру."""

        with self.database.connection() as connection:
            row = connection.execute(
                """
                SELECT *
                FROM equipment
                WHERE inventory_number = ? COLLATE NOCASE
                """,
                (inventory_number,),
            ).fetchone()

        return Equipment.from_mapping(row) if row is not None else None

    def get_all(
            self,
            search: str = "",
            category: str | None = None,
            status: str | None = None,
            active_only: bool = True,
            active_filter: bool | None = None,
    ) -> list[Equipment]:
        """Получить список техники с необязательными фильтрами."""

        query = "SELECT * FROM equipment WHERE 1 = 1"
        parameters: list[object] = []

        if active_filter is not None:
            query += " AND active = ?"
            parameters.append(int(active_filter))
        elif active_only:
            query += " AND active = 1"

        if search.strip():
            pattern = f"%{search.strip()}%"
            query += (
                " AND (name LIKE ? COLLATE NOCASE"
                " OR inventory_number LIKE ? COLLATE NOCASE)"
            )
            parameters.extend((pattern, pattern))

        if category:
            query += " AND category = ?"
            parameters.append(category)

        if status:
            query += " AND status = ?"
            parameters.append(status)

        query += " ORDER BY name COLLATE NOCASE, id"

        with self.database.connection() as connection:
            rows = connection.execute(query, parameters).fetchall()

        return [Equipment.from_mapping(row) for row in rows]

    def update(self, equipment: Equipment) -> bool:
        """Обновить существующую технику."""

        if equipment.id is None:
            raise ValueError("Нельзя обновить технику без идентификатора.")

        with self.database.connection() as connection:
            cursor = connection.execute(
                """
                UPDATE equipment
                SET name = ?,
                    category = ?,
                    inventory_number = ?,
                    year = ?,
                    status = ?,
                    location = ?,
                    responsible = ?,
                    current_hours = ?,
                    condition = ?,
                    service_interval = ?,
                    active = ?,
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
                """,
                (
                    equipment.name,
                    equipment.category,
                    equipment.inventory_number,
                    equipment.year,
                    equipment.status,
                    equipment.location,
                    equipment.responsible,
                    equipment.current_hours,
                    equipment.condition,
                    equipment.service_interval,
                    int(equipment.active),
                    equipment.id,
                ),
            )

        return cursor.rowcount > 0

    def delete(self, equipment_id: int) -> bool:
        """Удалить технику по идентификатору."""

        with self.database.connection() as connection:
            cursor = connection.execute(
                "DELETE FROM equipment WHERE id = ?",
                (equipment_id,),
            )

        return cursor.rowcount > 0
