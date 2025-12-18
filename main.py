import sys
import os
from PyQt5.QtWidgets import QApplication, QMessageBox
from PyQt5.QtGui import QIcon
from ui.main_window import MainWindow
from database import Database


def check_database_connection():
    """Проверка подключения к базе данных"""
    try:
        db = Database()
        if db.test_connection():
            print("✅ База данных доступна")
            return db
        else:
            return None
    except Exception as e:
        print(f"❌ Ошибка подключения к БД: {e}")
        return None


def main():
    if hasattr(sys, "_MEIPASS"):
        os.environ["QT_QPA_PLATFORM_PLUGIN_PATH"] = os.path.join(
            sys._MEIPASS, "PyQt5", "Qt5", "plugins"
        )

    print("🔄 Проверка подключения к базе данных...")
    db = check_database_connection()

    if db is None:
        error_msg = """
        Не удалось подключиться к базе данных.
        
        Возможные причины:
        1. PostgreSQL не запущен
        2. Неправильные параметры подключения в .env файле
        3. База данных 'bus_park' не существует
        4. Неверный пароль пользователя postgres
        
        Проверьте:
        - Файл .env в папке проекта
        - Запущена ли служба PostgreSQL
        - Существует ли база данных 'bus_park'
        
        Параметры подключения:
        """
        from config import Config

        error_msg += str(Config.get_db_config())

        QMessageBox.critical(None, "Ошибка подключения", error_msg)
        return

    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setApplicationName("Диспетчер автобусного парка")

    window = MainWindow(db)
    window.setWindowTitle("Диспетчер автобусного парка")
    window.show()

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
