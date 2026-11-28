from psycopg2 import OperationalError

from src.api import NominatimAPI, OpenSkyAPI
from src.countries import COUNTRIES
from src.data_collector import DataCollector
from src.db_init import DBInitializer
from src.db_loader import DBLoader
from src.db_manager import DBManager


def fill_database():
    """Создает БД и таблицы, сохраняет данные"""
    DBInitializer().setup()
    print("Собираю данные, пожалуйста подождите")
    data = DataCollector(NominatimAPI(), OpenSkyAPI()).collect(COUNTRIES)
    if not data:
        print("Не удалось собрать данные ни по одной стране")
        return
    DBLoader().save(data)
    print(f"Сохранено стран: {len(data)}")


def format_plane(plane: dict) -> str:
    """Превращает словарь-самолет в понятную строку"""
    return (f"{plane['callsign']} (над {plane['airspace_country']}, "
            f"страна регистрации: {plane['origin_country']}): {plane['speed']} м/с, {plane['altitude']} \n")


def show_report(manager: DBManager, keyword: str) -> None:
    """Выводит результаты всех методов у DBManager"""
    print("Страны и количество самолётов:\n")
    for row in manager.get_countries_and_aeroplanes_count():
        print(f"    {row['country']}: {row['aeroplanes_count']}\n")
    print(f"Всего самолётов в базе данных: {len(manager.get_all_aeroplanes())}\n")
    print(f"Средняя скорость: {manager.get_avg_speed()} м/с \n")
    fast_planes = manager.get_aeroplanes_with_higher_speed()
    print(f"Самолётов, скорость которых выше средней: {len(fast_planes)}. Первые 5: \n")
    for plane in fast_planes[:5]:
        print("     " + format_plane(plane))
    found = manager.get_aeroplanes_with_keyword(keyword)
    print(f"С позывным содержащим {keyword} найдено {len(found)}. Первые 5:\n")
    for plane in found[:5]:
        print("     " + format_plane(plane))


def main() -> None:
    """Запускает сбор данных в БД и выводит отчет"""
    try:
        fill_database()
    except (OperationalError, FileNotFoundError) as e:
        print(f"Не удалось подключиться к базе данных: {e}")
        return
    keyword = input("Введите часть позывного для поиска: \n").strip()
    show_report(DBManager(), keyword)


if __name__ == "__main__":
    main()
