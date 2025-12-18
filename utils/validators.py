import re


class Validators:
    @staticmethod
    def validate_russian_name(name):
        """Проверка ФИО на русские буквы, пробелы и дефисы"""
        pattern = r"^[А-ЯЁ][а-яё]+([ -][А-ЯЁ][а-яё]+){0,2}$"
        return bool(re.match(pattern, name.strip()))

    @staticmethod
    def validate_bus_number(number):
        """Проверка номера автобуса (формат: буквы и цифры)"""
        pattern = r"^[А-ЯA-Z0-9]{1,10}$"
        return bool(re.match(pattern, number.strip()))

    @staticmethod
    def validate_route_number(number):
        """Проверка номера маршрута (цифры и буквы)"""
        pattern = r"^[0-9А-ЯA-Z]{1,10}$"
        return bool(re.match(pattern, str(number).strip()))

    @staticmethod
    def validate_time_format(time_str):
        """Проверка формата времени HH:MM"""
        pattern = r"^([01]?[0-9]|2[0-3]):[0-5][0-9]$"
        return bool(re.match(pattern, time_str))

    @staticmethod
    def validate_positive_number(value, min_val=0, max_val=1000000):
        """Проверка положительного числа в диапазоне"""
        try:
            num = float(value)
            return min_val <= num <= max_val
        except ValueError:
            return False

    @staticmethod
    def validate_integer(value, min_val=0, max_val=100):
        """Проверка целого числа в диапазоне"""
        try:
            num = int(value)
            return min_val <= num <= max_val
        except ValueError:
            return False

    @staticmethod
    def validate_class_value(class_str):
        """Проверка класса водителя (1, 2, 3)"""
        return class_str in ["1", "2", "3"]
