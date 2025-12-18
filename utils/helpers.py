import datetime
from typing import List, Dict, Any


class Helpers:
    @staticmethod
    def format_datetime(dt):
        """Форматирование даты и времени"""
        if isinstance(dt, datetime.datetime):
            return dt.strftime("%d.%m.%Y %H:%M")
        elif isinstance(dt, datetime.date):
            return dt.strftime("%d.%m.%Y")
        elif isinstance(dt, datetime.time):
            return dt.strftime("%H:%M")
        return str(dt)

    @staticmethod
    def format_currency(amount):
        """Форматирование денежной суммы"""
        return f"{amount:,.2f} руб.".replace(",", " ")

    @staticmethod
    def format_distance(km):
        """Форматирование расстояния"""
        return f"{km:.1f} км"

    @staticmethod
    def calculate_total_salary(drivers: List[Dict[str, Any]]) -> float:
        """Подсчет общей суммы окладов"""
        total = 0.0
        for driver in drivers:
            if driver.get("is_active", True):
                total += float(driver.get("salary", 0))
        return total

    @staticmethod
    def calculate_total_distance(routes: List[Dict[str, Any]]) -> float:
        """Подсчет общей протяженности маршрутов"""
        total = 0.0
        for route in routes:
            total += float(route.get("distance_km", 0))
        return total

    @staticmethod
    def generate_report_title(report_type: str) -> str:
        """Генерация заголовка отчета"""
        titles = {
            "drivers": "Отчет по водителям",
            "buses": "Отчет по автобусам",
            "routes": "Отчет по маршрутам",
            "full": "Полный отчет по автопарку",
            "schedule": "Расписание движения автобусов",
        }
        return titles.get(report_type, "Отчет")

    @staticmethod
    def get_bus_type_name(type_id: int, bus_types: List[Dict[str, Any]]) -> str:
        """Получение названия типа автобуса по ID"""
        for bus_type in bus_types:
            if bus_type["type_id"] == type_id:
                return bus_type["type_name"]
        return "Неизвестный тип"
