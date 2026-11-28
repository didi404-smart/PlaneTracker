from configparser import ConfigParser
from pathlib import Path

DEFAULT_INI = Path(__file__).resolve().parent.parent / "database.ini"


def config(filename: str | Path = DEFAULT_INI, section: str = "postgresql") -> dict:
    """Читает параметры подключения к PostgreSQL из ini-файла. Возвращает словарь"""
    parser = ConfigParser()
    if not parser.read(filename, encoding="utf-8"):
        raise FileNotFoundError(f"Файл {filename} не найден")
    if not parser.has_section(section):
        raise ValueError(f"Раздел {section} не найден в файле {filename}")
    return dict(parser.items(section))
