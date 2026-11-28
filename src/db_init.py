from pathlib import Path

import psycopg2

from src.config import config

SCHEMA_PATH = Path(__file__).resolve().parent.parent / "sql" / "schema.sql"


class DBInitializer:
    """Создает БД и таблицы (если их нет)"""

    params: dict

    def __init__(self, params: dict | None = None) -> None:
        """Параметры подключения, по умолчанию - database.ini"""
        self.params = params or config()

    def create_db(self, recreate: bool = False) -> None:
        """Создает БД, при recreate=True существующая БД удаляется и создается новая"""
        db_name = self.params["database"]
        conn = psycopg2.connect(**{**self.params, "database": "postgres"})
        conn.autocommit = True
        try:
            with conn.cursor() as cur:
                if recreate:
                    cur.execute(f"DROP DATABASE IF EXISTS {db_name} WITH (FORCE)")
                cur.execute("SELECT 1 FROM pg_database WHERE datname = %s", (db_name,))
                if cur.fetchone() is None:
                    cur.execute(f"CREATE DATABASE {db_name}")
        finally:
            conn.close()

    def create_tables(self) -> None:
        """Создает таблицы, из файла sql/schema.sql"""
        schema = SCHEMA_PATH.read_text(encoding="utf-8")
        conn = psycopg2.connect(**self.params)
        try:
            with conn.cursor() as cur:
                cur.execute(schema)
                conn.commit()
        finally:
            conn.close()

    def setup(self, recreate: bool = False) -> None:
        """Создает БД, затем таблицы"""
        self.create_db(recreate)
        self.create_tables()
