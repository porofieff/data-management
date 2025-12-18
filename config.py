import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    DB_HOST = os.getenv("DB_HOST", "localhost")
    DB_PORT = os.getenv("DB_PORT", "5432")
    DB_NAME = os.getenv("DB_NAME", "bus_park")
    DB_USER = os.getenv("DB_USER", "postgres")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "")

    APP_TITLE = os.getenv("APP_TITLE", "Диспетчер автобусного парка")
    APP_VERSION = os.getenv("APP_VERSION", "1.0")
    DEBUG = os.getenv("DEBUG", "False").lower() == "true"

    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

    @classmethod
    def get_db_config(cls):
        return {
            "host": cls.DB_HOST,
            "port": cls.DB_PORT,
            "database": cls.DB_NAME,
            "user": cls.DB_USER,
            "password": cls.DB_PASSWORD,
        }

    @classmethod
    def validate_config(cls):
        """Проверка конфигурации"""
        errors = []

        if not cls.DB_HOST:
            errors.append("DB_HOST не указан")
        if not cls.DB_PORT:
            errors.append("DB_PORT не указан")
        if not cls.DB_NAME:
            errors.append("DB_NAME не указан")
        if not cls.DB_USER:
            errors.append("DB_USER не указан")

        if errors:
            raise ValueError(f"Ошибки в конфигурации: {', '.join(errors)}")

        return True
