from configparser import ConfigParser


def config(filename="database.ini", section="postgresql") -> dict:
    """Читает параметры подключения к PostgreSQL из ini-файла. Возвращает словарь"""
    parser = ConfigParser()
    if not parser.read(filename, encoding="utf-8"):
        raise FileNotFoundError(f"Файл {filename} не найден")
    if not parser.has_section(section):
        raise ValueError(f"Раздел {section} не найден в файле {filename}")
    return dict(parser.items(section))
