from PyQt5.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QMessageBox,
    QFormLayout,
    QTimeEdit,
    QSpinBox,
    QDoubleSpinBox,
)
from PyQt5.QtCore import Qt, QTime


class EditRouteDialog(QDialog):
    def __init__(self, db, route_id):
        super().__init__()
        self.db = db
        self.route_id = route_id
        self.init_ui()
        self.load_route_data()
        self.setWindowTitle("Редактировать маршрут")

    def init_ui(self):
        layout = QVBoxLayout()

        form_layout = QFormLayout()

        self.route_number_input = QLineEdit()
        form_layout.addRow("Номер маршрута:", self.route_number_input)

        self.start_time_edit = QTimeEdit()
        self.start_time_edit.setDisplayFormat("HH:mm")
        form_layout.addRow("Время начала движения:", self.start_time_edit)

        self.end_time_edit = QTimeEdit()
        self.end_time_edit.setDisplayFormat("HH:mm")
        form_layout.addRow("Время окончания движения:", self.end_time_edit)

        self.interval_spin = QSpinBox()
        self.interval_spin.setRange(1, 120)
        self.interval_spin.setSuffix(" минут")
        form_layout.addRow("Интервал движения:", self.interval_spin)

        self.distance_spin = QDoubleSpinBox()
        self.distance_spin.setRange(0.1, 1000)
        self.distance_spin.setDecimals(1)
        self.distance_spin.setSuffix(" км")
        form_layout.addRow("Протяженность маршрута:", self.distance_spin)

        layout.addLayout(form_layout)

        button_layout = QHBoxLayout()
        self.btn_save = QPushButton("Сохранить")
        self.btn_cancel = QPushButton("Отмена")

        button_layout.addStretch()
        button_layout.addWidget(self.btn_save)
        button_layout.addWidget(self.btn_cancel)

        layout.addLayout(button_layout)
        self.setLayout(layout)

        self.btn_save.clicked.connect(self.save_route)
        self.btn_cancel.clicked.connect(self.reject)

    def load_route_data(self):
        try:
            query = "SELECT * FROM routes WHERE route_id = %s"
            route = self.db.execute_query(query, (self.route_id,), fetch=True)[0]

            self.route_number_input.setText(route["route_number"])

            start_time = QTime.fromString(str(route["start_time"]), "HH:mm:ss")
            end_time = QTime.fromString(str(route["end_time"]), "HH:mm:ss")

            self.start_time_edit.setTime(start_time)
            self.end_time_edit.setTime(end_time)
            self.interval_spin.setValue(route["interval_minutes"])
            self.distance_spin.setValue(float(route["distance_km"]))

        except Exception as e:
            QMessageBox.critical(
                self, "Ошибка", f"Не удалось загрузить данные: {str(e)}"
            )

    def save_route(self):
        route_number = self.route_number_input.text().strip()
        if not route_number:
            QMessageBox.warning(self, "Ошибка", "Введите номер маршрута")
            return

        start_time = self.start_time_edit.time().toString("HH:mm:ss")
        end_time = self.end_time_edit.time().toString("HH:mm:ss")

        if start_time >= end_time:
            QMessageBox.warning(
                self, "Ошибка", "Время начала должно быть раньше времени окончания"
            )
            return

        if self.distance_spin.value() <= 0:
            QMessageBox.warning(
                self, "Ошибка", "Протяженность должна быть положительным числом"
            )
            return

        try:
            query = """
            UPDATE routes 
            SET route_number = %s, start_time = %s, end_time = %s, 
                interval_minutes = %s, distance_km = %s
            WHERE route_id = %s
            """
            params = (
                route_number,
                start_time,
                end_time,
                self.interval_spin.value(),
                self.distance_spin.value(),
                self.route_id,
            )

            self.db.execute_query(query, params)
            self.accept()

        except Exception as e:
            QMessageBox.critical(
                self, "Ошибка", f"Не удалось сохранить изменения: {str(e)}"
            )
