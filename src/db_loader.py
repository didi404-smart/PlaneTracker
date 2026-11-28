import psycopg2
from psycopg2.extras import execute_values

from src.config import config


class DBLoader:
    """Сохраняет данные о странах и самолётах в БД"""

    params: dict

    def __init__(self, params: dict | None = None) -> None:
        """Принимает параметры подключения; по умолчанию читает database.ini."""
        self.params = params or config()

    @staticmethod
    def save_country(cur, country: dict) -> int:
        """Добавляет страну (или обновляет ее границы), возвращает ее id"""
        south, north, west, east = country["bbox"]
        cur.execute(
            """
            INSERT INTO countries (name, south, north, west, east)
            VALUES (%s, %s, %s, %s, %s)
            ON CONFLICT (name) DO UPDATE
            SET south = EXCLUDED.south, north = EXCLUDED.north,
                west = EXCLUDED.west, east = EXCLUDED.east
            RETURNING id
            """,
            (country["name"], south, north, west, east),
        )
        return cur.fetchone()[0]

    @staticmethod
    def save_aeroplanes(cur, country_id: int, planes: list) -> None:
        """Заменяет самолёты страны на актуальный список (снимок в текущий момент)"""
        cur.execute("DELETE FROM aeroplanes WHERE country_id = %s", (country_id,))
        rows = {
            p.icao24: (country_id, p.icao24, p.callsign, p.origin_country, p.speed, p.altitude, p.on_ground)
            for p in planes
        }
        if rows:
            execute_values(
                cur,
                "INSERT INTO aeroplanes (country_id, icao24, callsign, origin_country, speed, altitude, on_ground) VALUES %s",
                list(rows.values()),
            )

    def save(self, data: list[dict]) -> None:
        """Сохраняет список стран с самолётами одной транзакции"""
        conn = psycopg2.connect(**self.params)
        try:
            with conn.cursor() as cur:
                for country in data:
                    country_id = self.save_country(cur, country)
                    self.save_aeroplanes(cur, country_id, country["aeroplanes"])
                conn.commit()
        finally:
            conn.close()
