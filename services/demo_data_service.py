"""Загрузка демонстрационных данных в пустую базу."""

from core.database import Database


class DemoDataService:
    def __init__(self, database: Database):
        self.database = database

    def load_if_empty(self) -> int:
        """Добавить технику и ТО, только если в базе ещё нет техники."""

        equipment_rows = [
            ("К-744Р", "Трактор", "DEMO-001", 2016, "Требует обслуживания", 2100, 1),
            ("ACROS 595 Plus", "Комбайн", "DEMO-002", 2020, "Исправна", 1490, 1),
            ("John Deere 9760", "Комбайн", "DEMO-003", 2015, "В ремонте", 3200, 1),
            ("МТЗ-82", "Трактор", "DEMO-004", 2018, "Исправна", 1100, 1),
            ("BELARUS 1221", "Трактор", "DEMO-005", 2019, "Исправна", 860, 1),
            ("Amazone D9", "Сеялка", "DEMO-006", 2021, "Исправна", 430, 1),
            ("ОП-2000", "Опрыскиватель", "DEMO-007", 2022, "Исправна", 315, 1),
            ("КПС-4", "Культиватор", "DEMO-008", 2017, "Требует обслуживания", 720, 1),
            ("Амкодор 342С", "Погрузчик", "DEMO-009", 2014, "Списана", 2560, 0),
            ("КамАЗ 43118", "Автомобиль", "DEMO-010", 2012, "Списана", 4100, 0),
        ]

        maintenance_rows = [
            (0, "2025-08-15", "Плановое ТО", 1800, 12000, "Замена масла"),
            (0, "2026-03-10", "Диагностика", 2050, 4500, "Проверка двигателя"),
            (1, "2026-04-20", "Плановое ТО", 1350, 18000, "Замена фильтров"),
            (2, "2026-02-12", "Ремонт", 3000, 32000, "Ремонт ходовой части"),
        ]

        with self.database.connection() as connection:
            count = connection.execute(
                "SELECT COUNT(*) FROM equipment"
            ).fetchone()[0]

            if count > 0:
                return 0

            equipment_ids = []

            for row in equipment_rows:
                cursor = connection.execute(
                    """
                    INSERT INTO equipment (
                        name, category, inventory_number, year,
                        status, current_hours, active
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    row,
                )
                equipment_ids.append(cursor.lastrowid)

            for index, service_date, service_type, hours, cost, description in maintenance_rows:
                connection.execute(
                    """
                    INSERT INTO maintenance_records (
                        equipment_id, service_date, service_type,
                        hours_at_service, cost, description
                    )
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        equipment_ids[index],
                        service_date,
                        service_type,
                        hours,
                        cost,
                        description,
                    ),
                )

        return len(equipment_rows)