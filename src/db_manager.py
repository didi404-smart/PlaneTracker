import psycopg2
from psycopg2.extras import RealDictCursor

from src.config import config


class DBManager:
    """Выполняет запросы к данным"""

    params: dict

    def __init__(self, params: tuple | dict | None = None) -> None:
        """Принимает параметры подключения; по умолчанию читает database.ini."""
        self.params = params or config()

    def fetch(self, query: str, params: dict | None = None) -> list[dict]:
        """Возвращает строки в виде словарей"""
        conn = psycopg2.connect(**self.params)
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(query, params)
                return [dict(row) for row in cur.fetchall()]
        finally:
            conn.close()

    def get_countries_and_aeroplanes_count(self) -> list[dict]:
        """Возвращает все страны и количество самолётов в их воздушном пространстве"""
        return self.fetch("""
            SELECT c.name AS country, COUNT(a.id) AS aeroplanes_count
            FROM countries AS c
            LEFT JOIN aeroplanes AS a ON a.country_id = c.id
            GROUP BY c.id, c.name
            ORDER BY aeroplanes_count DESC, c.name
            """)

    def get_all_aeroplanes(self) -> list[dict]:
        """Возвращает все самолеты"""
        return self.fetch("""
            SELECT c.name AS airspace_country, a.icao24, a.callsign, a.origin_country, a.speed, a.altitude, a.on_ground
            FROM aeroplanes AS a
            JOIN countries AS c ON c.id = a.country_id
            ORDER BY c.name, a.callsign
            """)

    def get_avg_speed(self) -> float | None:
        """Возвращает среднюю скорость по всем самолётам (до 2 знаков)"""
        rows = self.fetch("SELECT AVG(speed) AS avg_speed FROM aeroplanes")
        value = rows[0]["avg_speed"]
        return round(value, 2) if value is not None else None

    def get_aeroplanes_with_higher_speed(self) -> list[dict]:
        """Возвращает самолёты, скорость которых выше средней"""
        return self.fetch("""
            SELECT c.name AS airspace_country, a.icao24, a.callsign, a.origin_country, a.speed, a.altitude, a.on_ground
            FROM aeroplanes AS a
            JOIN countries AS c ON c.id = a.country_id
            WHERE a.speed > (SELECT AVG(speed) FROM aeroplanes)
            ORDER BY a.speed DESC
            """)

    def get_aeroplanes_with_keyword(self, keyword: str) -> list[dict]:
        """Возвращает самолёты, в которых есть переданные символы"""
        keyword = keyword.strip() or "ACA"
        if not keyword:
            raise ValueError("Ключевое слово не может быть пустым")
        keyword = keyword.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        return self.fetch(
            """
            SELECT c.name AS airspace_country, a.icao24, a.callsign, a.origin_country, a.speed, a.altitude, a.on_ground
            FROM aeroplanes AS a
            JOIN countries AS c ON c.id = a.country_id
            WHERE a.callsign ILIKE %s 
            ORDER BY c.name, a.callsign
            """,
            (f"%{keyword}%",),
        )
