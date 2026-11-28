import time

from requests import RequestException

from src.aeroplane import Aeroplane
from src.base_api import BaseAPI


class DataCollector:
    """Собирает границы стран + самолёты в воздушном пространстве"""

    geo_api: BaseAPI
    aeroplane_api: BaseAPI

    def __init__(self, geo_api: BaseAPI, aeroplane_api: BaseAPI, delay: float = 1.0) -> None:
        """Принимает два API и паузу (в секундах) между запросами стран."""
        self.geo_api = geo_api
        self.aeroplane_api = aeroplane_api
        self.delay = delay

    @staticmethod
    def parse_aeroplanes(states: list | None) -> list[Aeroplane]:
        """Превращает записи OpenSky в объекты Aeroplane"""
        planes = []
        for state in states or []:
            try:
                planes.append(Aeroplane.plane_from_opensky(state))
            except ValueError, TypeError:
                continue
        return planes

    def collect_country(self, name: str) -> dict:
        """Возвращает данные страны name: название, границы и самолёты"""
        bbox = self.geo_api.get_data(name)
        resp = self.aeroplane_api.get_data(bbox)
        return {
            "name": name,
            "bbox": [float(value) for value in bbox],
            "aeroplanes": self.parse_aeroplanes(resp.get("states")),
        }

    def collect(self, countries: list[str]) -> list[dict]:
        """Возвращает данные по всем странам"""
        res = []
        for num, name in enumerate(countries):
            if num:
                time.sleep(self.delay)
            try:
                res.append(self.collect_country(name))
            except (RequestException, ValueError) as e:
                print(f"Пропускаю страну {name}: {e}")
        return res
