from PyQt5.QtWidgets import (
    QMainWindow,
    QTabWidget,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QStatusBar,
    QMessageBox,
    QAction,
    QMenuBar,
    QMenu,
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QKeySequence
from ui.drivers_tab import DriversTab
from ui.buses_tab import BusesTab
from ui.routes_tab import RoutesTab
from ui.reports_tab import ReportsTab
from database import Database


class MainWindow(QMainWindow):
    def __init__(self, db: Database):
        super().__init__()
        self.db = db
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("Диспетчер автобусного парка")
        self.setGeometry(100, 100, 1400, 800)

        self.create_menu()

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout(central_widget)

        toolbar_layout = QHBoxLayout()

        self.btn_refresh = QPushButton("🔄 Обновить все")
        self.btn_refresh.clicked.connect(self.refresh_all)

        self.btn_export = QPushButton("📊 Экспорт отчета")
        self.btn_export.clicked.connect(self.export_report)

        self.btn_statistics = QPushButton("📈 Статистика")
        self.btn_statistics.clicked.connect(self.show_statistics)

        toolbar_layout.addWidget(self.btn_refresh)
        toolbar_layout.addStretch()
        toolbar_layout.addWidget(self.btn_statistics)
        toolbar_layout.addWidget(self.btn_export)

        self.tab_widget = QTabWidget()

        self.drivers_tab = DriversTab(self.db)
        self.buses_tab = BusesTab(self.db)
        self.routes_tab = RoutesTab(self.db)
        self.reports_tab = ReportsTab(self.db)

        self.tab_widget.addTab(self.drivers_tab, "👤 Водители")
        self.tab_widget.addTab(self.buses_tab, "🚌 Автобусы")
        self.tab_widget.addTab(self.routes_tab, "🛣️ Маршруты")
        self.tab_widget.addTab(self.reports_tab, "📋 Отчеты")

        main_layout.addLayout(toolbar_layout)
        main_layout.addWidget(self.tab_widget)

        self.statusBar().showMessage("Готово")

    def create_menu(self):
        menubar = self.menuBar()

        file_menu = menubar.addMenu("Файл")

        exit_action = QAction("Выход", self)
        exit_action.setShortcut(QKeySequence.Quit)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

        data_menu = menubar.addMenu("Данные")

        refresh_action = QAction("Обновить все", self)
        refresh_action.setShortcut(QKeySequence.Refresh)
        refresh_action.triggered.connect(self.refresh_all)
        data_menu.addAction(refresh_action)

        help_menu = menubar.addMenu("Справка")

        about_action = QAction("О программе", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)

    def refresh_all(self):
        """Обновить все вкладки"""
        try:
            self.drivers_tab.refresh_data()
            self.buses_tab.refresh_data()
            self.routes_tab.refresh_data()
            self.reports_tab.refresh_data()
            self.statusBar().showMessage("Данные обновлены")
        except Exception as e:
            QMessageBox.critical(
                self, "Ошибка", f"Не удалось обновить данные: {str(e)}"
            )

    def export_report(self):
        """Экспорт отчета в текстовый файл"""
        try:
            from datetime import datetime

            filename = f"отчет_автопарка_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"

            query = """
            SELECT 
                r.route_number,
                TO_CHAR(r.start_time, 'HH24:MI') as start_time,
                r.interval_minutes,
                r.distance_km,
                b.bus_number,
                bt.type_name,
                d.full_name,
                d.class,
                d.experience_years
            FROM routes r
            LEFT JOIN buses b ON r.route_id = b.route_id AND b.is_active = TRUE
            LEFT JOIN bus_types bt ON b.type_id = bt.type_id
            LEFT JOIN drivers d ON b.bus_id = d.bus_id AND d.is_active = TRUE
            ORDER BY r.route_number, b.bus_number
            """

            data = self.db.execute_query(query, fetch=True)

            with open(filename, "w", encoding="utf-8") as f:
                f.write("=" * 60 + "\n")
                f.write("ОТЧЕТ ПО АВТОПАРКУ\n")
                f.write(
                    f"Сформирован: {datetime.now().strftime('%d.%m.%Y %H:%M:%S')}\n"
                )
                f.write("=" * 60 + "\n\n")

                total_routes = len(set(row["route_number"] for row in data))
                total_buses = len(
                    set(row["bus_number"] for row in data if row["bus_number"])
                )
                total_drivers = len(
                    set(row["full_name"] for row in data if row["full_name"])
                )

                f.write(f"Всего маршрутов: {total_routes}\n")
                f.write(f"Всего автобусов: {total_buses}\n")
                f.write(f"Всего водителей: {total_drivers}\n")
                f.write("-" * 60 + "\n\n")

                current_route = None
                for row in data:
                    if row["route_number"] != current_route:
                        current_route = row["route_number"]
                        f.write(f"\nМАРШРУТ №{row['route_number']}\n")
                        f.write(f"Начало: {row['start_time']}\n")
                        f.write(f"Интервал: {row['interval_minutes']} мин\n")
                        f.write(f"Протяженность: {row['distance_km']} км\n")
                        f.write("-" * 40 + "\n")

                    if row["bus_number"]:
                        f.write(f"  Автобус: {row['bus_number']}\n")
                        f.write(f"    Тип: {row['type_name']}\n")
                        if row["full_name"]:
                            f.write(f"    Водитель: {row['full_name']}\n")
                            f.write(
                                f"    Класс: {row['class']}, Стаж: {row['experience_years']} лет\n"
                            )
                        else:
                            f.write(f"    Водитель: не назначен\n")
                        f.write("\n")

            QMessageBox.information(
                self, "Успех", f"Отчет сохранен в файл:\n{filename}"
            )

        except Exception as e:
            QMessageBox.critical(
                self, "Ошибка", f"Не удалось экспортировать отчет: {str(e)}"
            )

    def show_statistics(self):
        """Показать статистику автопарка"""
        try:
            queries = {
                "Водители": "SELECT COUNT(*) FROM drivers WHERE is_active = TRUE",
                "Автобусы": "SELECT COUNT(*) FROM buses WHERE is_active = TRUE",
                "Маршруты": "SELECT COUNT(*) FROM routes",
                "Общая протяженность маршрутов": "SELECT SUM(distance_km) FROM routes",
                "Средний оклад водителей": "SELECT AVG(salary) FROM drivers WHERE is_active = TRUE",
                "Автобусы без водителей": """
                    SELECT COUNT(*) FROM buses 
                    WHERE is_active = TRUE 
                    AND bus_id NOT IN (
                        SELECT bus_id FROM drivers 
                        WHERE bus_id IS NOT NULL AND is_active = TRUE
                    )
                """,
            }

            stats_text = "📊 СТАТИСТИКА АВТОПАРКА\n"
            stats_text += "=" * 40 + "\n"

            for name, query in queries.items():
                result = self.db.execute_query(query, fetch=True)
                if result and result[0][0]:
                    value = result[0][0]
                    if name == "Средний оклад водителей":
                        stats_text += f"{name}: {float(value):.2f} руб.\n"
                    elif name == "Общая протяженность маршрутов":
                        stats_text += f"{name}: {float(value):.1f} км\n"
                    else:
                        stats_text += f"{name}: {value}\n"

            QMessageBox.information(self, "Статистика", stats_text)

        except Exception as e:
            QMessageBox.critical(
                self, "Ошибка", f"Не удалось получить статистику: {str(e)}"
            )

    def show_about(self):
        """Показать информацию о программе"""
        about_text = """
        Диспетчер автобусного парка
        
        Версия 1.0
        
        Программа для управления:
        - Водителями автобусов
        - Автобусным парком
        - Маршрутами движения
        
        Функции:
        • Учет водителей, автобусов и маршрутов
        • Формирование отчетов
        • Поиск и фильтрация данных
        """

        QMessageBox.about(self, "О программе", about_text)
