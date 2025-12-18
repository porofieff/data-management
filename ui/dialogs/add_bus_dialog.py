from PyQt5.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QComboBox,
    QMessageBox,
    QFormLayout,
)
from PyQt5.QtCore import Qt


class AddBusDialog(QDialog):
    def __init__(self, db, bus_id=None):
        super().__init__()
        self.db = db
        self.bus_id = bus_id
        self.init_ui()

        if bus_id:
            self.load_bus_data()
            self.setWindowTitle("Редактировать автобус")
        else:
            self.setWindowTitle("Добавить новый автобус")

    def init_ui(self):
        layout = QVBoxLayout()

        form_layout = QFormLayout()

        self.bus_number_input = QLineEdit()
        form_layout.addRow("Номер автобуса:", self.bus_number_input)

        self.type_combo = QComboBox()
        self.load_bus_types()
        form_layout.addRow("Тип автобуса:", self.type_combo)

        self.route_combo = QComboBox()
        self.load_available_routes()
        form_layout.addRow("Назначить на маршрут:", self.route_combo)

        layout.addLayout(form_layout)

        button_layout = QHBoxLayout()
        self.btn_save = QPushButton("Сохранить")
        self.btn_cancel = QPushButton("Отмена")

        button_layout.addStretch()
        button_layout.addWidget(self.btn_save)
        button_layout.addWidget(self.btn_cancel)

        layout.addLayout(button_layout)
        self.setLayout(layout)

        self.btn_save.clicked.connect(self.save_bus)
        self.btn_cancel.clicked.connect(self.reject)

        self.type_combo.currentIndexChanged.connect(self.update_capacity_label)

    def load_bus_types(self):
        try:
            bus_types = self.db.get_bus_types()
            for bus_type in bus_types:
                self.type_combo.addItem(
                    f"{bus_type['type_name']} ({bus_type['capacity']} мест)",
                    bus_type["type_id"],
                )
        except Exception as e:
            QMessageBox.warning(
                self, "Ошибка", f"Не удалось загрузить типы автобусов: {str(e)}"
            )

    def load_available_routes(self):
        try:
            routes = self.db.get_available_routes()
            self.route_combo.addItem("Не назначен", None)
            for route in routes:
                self.route_combo.addItem(
                    f"Маршрут {route['route_number']}", route["route_id"]
                )
        except Exception as e:
            QMessageBox.warning(
                self, "Ошибка", f"Не удалось загрузить список маршрутов: {str(e)}"
            )

    def update_capacity_label(self):
        pass

    def load_bus_data(self):
        try:
            query = """
            SELECT b.*, bt.type_name
            FROM buses b
            JOIN bus_types bt ON b.type_id = bt.type_id
            WHERE b.bus_id = %s
            """
            bus = self.db.execute_query(query, (self.bus_id,), fetch=True)[0]

            self.bus_number_input.setText(bus["bus_number"])

            for i in range(self.type_combo.count()):
                if self.type_combo.itemData(i) == bus["type_id"]:
                    self.type_combo.setCurrentIndex(i)
                    break

            if bus["route_id"]:
                for i in range(self.route_combo.count()):
                    if self.route_combo.itemData(i) == bus["route_id"]:
                        self.route_combo.setCurrentIndex(i)
                        break

        except Exception as e:
            QMessageBox.critical(
                self, "Ошибка", f"Не удалось загрузить данные: {str(e)}"
            )

    def save_bus(self):
        bus_number = self.bus_number_input.text().strip()
        if not bus_number:
            QMessageBox.warning(self, "Ошибка", "Введите номер автобуса")
            return

        try:
            type_id = self.type_combo.currentData()
            route_id = self.route_combo.currentData()

            if self.bus_id:
                query = """
                UPDATE buses 
                SET bus_number = %s, type_id = %s, route_id = %s
                WHERE bus_id = %s
                """
                params = (bus_number, type_id, route_id, self.bus_id)
            else:
                query = """
                INSERT INTO buses (bus_number, type_id, route_id, is_active)
                VALUES (%s, %s, %s, TRUE)
                """
                params = (bus_number, type_id, route_id)

            self.db.execute_query(query, params)
            self.accept()

        except Exception as e:
            QMessageBox.critical(
                self, "Ошибка", f"Не удалось сохранить данные: {str(e)}"
            )
