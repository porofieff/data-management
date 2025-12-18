from PyQt5.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QMessageBox,
    QLabel,
    QComboBox,
    QGroupBox,
    QTextEdit,
    QSplitter,
    QTabWidget,
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont


class ReportsTab(QWidget):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.init_ui()
        self.load_initial_data()

    def init_ui(self):
        layout = QVBoxLayout()

        query_group = QGroupBox("Запросы диспетчера")
        query_layout = QVBoxLayout()

        route_layout = QHBoxLayout()
        route_layout.addWidget(QLabel("Выберите маршрут:"))

        self.route_combo = QComboBox()
        self.route_combo.addItem("Все маршруты", None)
        route_layout.addWidget(self.route_combo)

        route_layout.addStretch()

        driver_layout = QHBoxLayout()
        driver_layout.addWidget(QLabel("Выберите водителя:"))

        self.driver_combo = QComboBox()
        self.driver_combo.addItem("Все водители", None)
        driver_layout.addWidget(self.driver_combo)

        driver_layout.addStretch()
        query_layout.addLayout(route_layout)
        query_layout.addLayout(driver_layout)

        buttons_layout1 = QHBoxLayout()

        self.btn_drivers_on_route = QPushButton("👥 Водители на маршруте")
        self.btn_buses_on_route = QPushButton("🚌 Автобусы на маршруте")
        self.btn_route_info = QPushButton("🛣️ Информация о маршруте")

        buttons_layout1.addWidget(self.btn_drivers_on_route)
        buttons_layout1.addWidget(self.btn_buses_on_route)
        buttons_layout1.addWidget(self.btn_route_info)
        buttons_layout1.addStretch()

        buttons_layout2 = QHBoxLayout()

        self.btn_all_routes = QPushButton("📋 Все маршруты")
        self.btn_driver_buses = QPushButton("👨‍✈️ Автобусы водителя")
        self.btn_park_report = QPushButton("🏢 Отчет по автопарку")
        self.btn_schedule = QPushButton("⏰ Расписание движения")

        buttons_layout2.addWidget(self.btn_all_routes)
        buttons_layout2.addWidget(self.btn_driver_buses)
        buttons_layout2.addWidget(self.btn_park_report)
        buttons_layout2.addWidget(self.btn_schedule)
        buttons_layout2.addStretch()

        query_layout.addLayout(buttons_layout1)
        query_layout.addLayout(buttons_layout2)

        query_group.setLayout(query_layout)

        splitter = QSplitter(Qt.Vertical)

        self.table = QTableWidget()
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setAlternatingRowColors(True)

        self.text_report = QTextEdit()
        self.text_report.setReadOnly(True)
        self.text_report.setFont(QFont("Courier New", 10))

        splitter.addWidget(self.table)
        splitter.addWidget(self.text_report)
        splitter.setSizes([400, 200])

        layout.addWidget(query_group)
        layout.addWidget(splitter)

        self.setLayout(layout)

        self.btn_drivers_on_route.clicked.connect(self.show_drivers_on_route)
        self.btn_buses_on_route.clicked.connect(self.show_buses_on_route)
        self.btn_route_info.clicked.connect(self.show_route_info)
        self.btn_all_routes.clicked.connect(self.show_all_routes)
        self.btn_driver_buses.clicked.connect(self.show_driver_buses)
        self.btn_park_report.clicked.connect(self.show_park_report)
        self.btn_schedule.clicked.connect(self.show_schedule)

    def load_initial_data(self):
        """Загрузить данные в комбобоксы"""
        try:
            routes = self.db.get_available_routes()
            for route in routes:
                self.route_combo.addItem(
                    f"Маршрут {route['route_number']}", route["route_id"]
                )

            drivers = self.db.execute_query(
                "SELECT driver_id, full_name FROM drivers WHERE is_active = TRUE ORDER BY full_name",
                fetch=True,
            )
            for driver in drivers:
                self.driver_combo.addItem(driver["full_name"], driver["driver_id"])

        except Exception as e:
            print(f"Ошибка загрузки данных: {e}")

    def execute_and_display(self, query, params=None, headers=None, report_text=None):
        """Выполнить запрос и отобразить результаты"""
        try:
            data = self.db.execute_query(query, params, fetch=True)

            if not data:
                self.table.clear()
                self.table.setRowCount(0)
                self.table.setColumnCount(0)
                self.text_report.setText("Данные не найдены")
                return

            if headers:
                self.table.setColumnCount(len(headers))
                self.table.setHorizontalHeaderLabels(headers)
            else:
                self.table.setColumnCount(len(data[0].keys()))
                self.table.setHorizontalHeaderLabels(
                    [key.replace("_", " ").title() for key in data[0].keys()]
                )

            self.table.setRowCount(len(data))

            for row_idx, row in enumerate(data):
                for col_idx, value in enumerate(row.values()):
                    item = QTableWidgetItem(str(value) if value is not None else "")
                    item.setFlags(item.flags() & ~Qt.ItemIsEditable)
                    self.table.setItem(row_idx, col_idx, item)

            if report_text:
                self.text_report.setText(report_text)
            else:
                report = "=" * 80 + "\n"
                report += "ОТЧЕТ\n"
                report += "=" * 80 + "\n\n"

                if headers:
                    report += " | ".join(headers) + "\n"
                    report += "-" * 80 + "\n"

                for row in data:
                    report += (
                        " | ".join(
                            str(val) if val is not None else "" for val in row.values()
                        )
                        + "\n"
                    )

                report += "\n" + "=" * 80 + "\n"
                report += f"Всего записей: {len(data)}\n"

                self.text_report.setText(report)

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка выполнения запроса: {str(e)}")

    def show_drivers_on_route(self):
        route_id = self.route_combo.currentData()
        if route_id is None:
            QMessageBox.warning(self, "Внимание", "Выберите маршрут")
            return

        query = """
        SELECT d.full_name, d.class, d.experience_years, d.salary, b.bus_number
        FROM drivers d
        JOIN buses b ON d.bus_id = b.bus_id
        WHERE b.route_id = %s AND d.is_active = TRUE AND b.is_active = TRUE
        ORDER BY d.full_name
        """

        route_number = self.route_combo.currentText().replace("Маршрут ", "")
        report_text = f"ВОДИТЕЛИ НА МАРШРУТЕ {route_number}\n"
        report_text += "=" * 60 + "\n\n"

        self.execute_and_display(
            query,
            (route_id,),
            ["ФИО водителя", "Класс", "Стаж (лет)", "Оклад, руб.", "Автобус"],
            report_text,
        )

    def show_buses_on_route(self):
        route_id = self.route_combo.currentData()
        if route_id is None:
            QMessageBox.warning(self, "Внимание", "Выберите маршрут")
            return

        query = """
        SELECT b.bus_number, bt.type_name, bt.capacity, d.full_name as driver_name
        FROM buses b
        JOIN bus_types bt ON b.type_id = bt.type_id
        LEFT JOIN drivers d ON b.bus_id = d.bus_id AND d.is_active = TRUE
        WHERE b.route_id = %s AND b.is_active = TRUE
        ORDER BY b.bus_number
        """

        route_number = self.route_combo.currentText().replace("Маршрут ", "")
        report_text = f"АВТОБУСЫ НА МАРШРУТЕ {route_number}\n"
        report_text += "=" * 60 + "\n\n"

        self.execute_and_display(
            query,
            (route_id,),
            ["Номер автобуса", "Тип", "Вместимость", "Водитель"],
            report_text,
        )

    def show_route_info(self):
        query = """
        SELECT route_number, 
               TO_CHAR(start_time, 'HH24:MI') as "Начало",
               TO_CHAR(end_time, 'HH24:MI') as "Конец",
               interval_minutes as "Интервал (мин)",
               distance_km as "Протяженность (км)"
        FROM routes
        ORDER BY route_number
        """

        report_text = "ИНФОРМАЦИЯ О МАРШРУТАХ\n"
        report_text += "=" * 80 + "\n\n"

        self.execute_and_display(
            query,
            headers=[
                "Номер маршрута",
                "Начало",
                "Конец",
                "Интервал (мин)",
                "Протяженность (км)",
            ],
            report_text=report_text,
        )

    def show_all_routes(self):
        query = """
        SELECT route_number, distance_km,
               COUNT(b.bus_id) as buses_count,
               STRING_AGG(b.bus_number, ', ') as bus_numbers
        FROM routes r
        LEFT JOIN buses b ON r.route_id = b.route_id AND b.is_active = TRUE
        GROUP BY r.route_id, r.route_number, r.distance_km
        ORDER BY r.route_number
        """

        report_text = "ВСЕ МАРШРУТЫ С АВТОБУСАМИ\n"
        report_text += "=" * 80 + "\n\n"

        self.execute_and_display(
            query,
            headers=[
                "Номер маршрута",
                "Протяженность (км)",
                "Кол-во автобусов",
                "Номера автобусов",
            ],
            report_text=report_text,
        )

    def show_driver_buses(self):
        driver_id = self.driver_combo.currentData()
        if driver_id is None:
            QMessageBox.warning(self, "Внимание", "Выберите водителя")
            return

        query = """
        SELECT d.full_name, b.bus_number, bt.type_name, 
               r.route_number, r.distance_km
        FROM drivers d
        JOIN buses b ON d.bus_id = b.bus_id
        JOIN bus_types bt ON b.type_id = bt.type_id
        LEFT JOIN routes r ON b.route_id = r.route_id
        WHERE d.driver_id = %s AND d.is_active = TRUE AND b.is_active = TRUE
        """

        driver_name = self.driver_combo.currentText()
        report_text = f"АВТОБУСЫ ВОДИТЕЛЯ: {driver_name}\n"
        report_text += "=" * 60 + "\n\n"

        self.execute_and_display(
            query,
            (driver_id,),
            ["Водитель", "Автобус", "Тип", "Маршрут", "Протяженность (км)"],
            report_text,
        )

    def show_park_report(self):
        query = """
        SELECT 
            bt.type_name as "Тип автобуса",
            COUNT(b.bus_id) as "Всего",
            SUM(CASE WHEN b.is_active THEN 1 ELSE 0 END) as "Активных",
            STRING_AGG(DISTINCT r.route_number, ', ') as "Маршруты"
        FROM bus_types bt
        LEFT JOIN buses b ON bt.type_id = b.type_id
        LEFT JOIN routes r ON b.route_id = r.route_id
        GROUP BY bt.type_id, bt.type_name
        ORDER BY bt.type_name
        """

        stats_query = """
        SELECT 
            (SELECT COUNT(*) FROM drivers WHERE is_active = TRUE) as total_drivers,
            (SELECT COUNT(*) FROM routes) as total_routes,
            (SELECT SUM(distance_km) FROM routes) as total_distance,
            (SELECT AVG(salary) FROM drivers WHERE is_active = TRUE) as avg_salary
        """

        stats = self.db.execute_query(stats_query, fetch=True)[0]

        report_text = "ПОЛНЫЙ ОТЧЕТ ПО АВТОПАРКУ\n"
        report_text += "=" * 80 + "\n\n"
        report_text += f"Всего водителей: {stats['total_drivers']}\n"
        report_text += f"Всего маршрутов: {stats['total_routes']}\n"
        report_text += (
            f"Общая протяженность: {float(stats['total_distance'] or 0):.1f} км\n"
        )
        report_text += (
            f"Средний оклад водителя: {float(stats['avg_salary'] or 0):.2f} руб.\n"
        )
        report_text += "=" * 80 + "\n\n"

        self.execute_and_display(
            query,
            headers=["Тип автобуса", "Всего", "Активных", "Маршруты"],
            report_text=report_text,
        )

    def show_schedule(self):
        query = """
        SELECT 
            r.route_number,
            TO_CHAR(r.start_time, 'HH24:MI') as start_time,
            TO_CHAR(r.end_time, 'HH24:MI') as end_time,
            r.interval_minutes,
            b.bus_number,
            d.full_name
        FROM routes r
        LEFT JOIN buses b ON r.route_id = b.route_id AND b.is_active = TRUE
        LEFT JOIN drivers d ON b.bus_id = d.bus_id AND d.is_active = TRUE
        ORDER BY r.start_time, r.route_number, b.bus_number
        """

        report_text = "РАСПИСАНИЕ ДВИЖЕНИЯ АВТОБУСОВ\n"
        report_text += "=" * 80 + "\n\n"

        self.execute_and_display(
            query,
            headers=["Маршрут", "Начало", "Конец", "Интервал", "Автобус", "Водитель"],
            report_text=report_text,
        )
