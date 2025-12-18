from PyQt5.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QComboBox,
    QMessageBox,
    QSpinBox,
    QDoubleSpinBox,
    QFormLayout,
    QDateEdit,
)
from PyQt5.QtCore import Qt, QDate


class AddDriverDialog(QDialog):
    def __init__(self, db, driver_id=None):
        super().__init__()
        self.db = db
        self.driver_id = driver_id
        self.init_ui()

        if driver_id:
            self.load_driver_data()
            self.setWindowTitle("Редактировать водителя")
        else:
            self.setWindowTitle("Добавить нового водителя")

    def init_ui(self):
        layout = QVBoxLayout()

        form_layout = QFormLayout()

        self.name_input = QLineEdit()
        form_layout.addRow("ФИО:", self.name_input)

        self.class_combo = QComboBox()
        self.class_combo.addItems(["1", "2", "3"])
        form_layout.addRow("Класс (1-3):", self.class_combo)

        self.experience_spin = QSpinBox()
        self.experience_spin.setRange(0, 50)
        self.experience_spin.setSuffix(" лет")
        form_layout.addRow("Стаж работы:", self.experience_spin)

        self.salary_spin = QDoubleSpinBox()
        self.salary_spin.setRange(0, 200000)
        self.salary_spin.setDecimals(2)
        self.salary_spin.setPrefix("₽ ")
        form_layout.addRow("Оклад:", self.salary_spin)

        if self.driver_id:
            self.hire_date_edit = QDateEdit()
            self.hire_date_edit.setCalendarPopup(True)
            self.hire_date_edit.setDisplayFormat("dd.MM.yyyy")
            form_layout.addRow("Дата приема:", self.hire_date_edit)
        else:
            self.hire_date_edit = None

        self.bus_combo = QComboBox()
        self.load_available_buses()
        form_layout.addRow("Закрепить за автобусом:", self.bus_combo)

        layout.addLayout(form_layout)

        button_layout = QHBoxLayout()
        self.btn_save = QPushButton("Сохранить")
        self.btn_cancel = QPushButton("Отмена")

        button_layout.addStretch()
        button_layout.addWidget(self.btn_save)
        button_layout.addWidget(self.btn_cancel)

        layout.addLayout(button_layout)
        self.setLayout(layout)

        self.btn_save.clicked.connect(self.save_driver)
        self.btn_cancel.clicked.connect(self.reject)

    def load_available_buses(self):
        try:
            buses = self.db.get_available_buses()

            self.bus_combo.addItem("Не закреплен", None)
            for bus in buses:
                self.bus_combo.addItem(bus["bus_number"], bus["bus_id"])

        except Exception as e:
            QMessageBox.warning(
                self, "Ошибка", f"Не удалось загрузить список автобусов: {str(e)}"
            )

    def load_driver_data(self):
        try:
            query = "SELECT * FROM drivers WHERE driver_id = %s"
            driver = self.db.execute_query(query, (self.driver_id,), fetch=True)[0]

            self.name_input.setText(driver["full_name"])
            self.class_combo.setCurrentText(str(driver["class"]))
            self.experience_spin.setValue(driver["experience_years"])
            self.salary_spin.setValue(float(driver["salary"]))

            if self.hire_date_edit:
                self.hire_date_edit.setDate(
                    QDate.fromString(str(driver["hire_date"]), "yyyy-MM-dd")
                )

            if driver["bus_id"]:
                for i in range(self.bus_combo.count()):
                    if self.bus_combo.itemData(i) == driver["bus_id"]:
                        self.bus_combo.setCurrentIndex(i)
                        break

        except Exception as e:
            QMessageBox.critical(
                self, "Ошибка", f"Не удалось загрузить данные: {str(e)}"
            )

    def save_driver(self):
        if not self.name_input.text().strip():
            QMessageBox.warning(self, "Ошибка", "Введите ФИО водителя")
            return

        if self.salary_spin.value() <= 0:
            QMessageBox.warning(
                self, "Ошибка", "Оклад должен быть положительным числом"
            )
            return

        try:
            bus_id = self.bus_combo.currentData()

            if self.driver_id:
                query = """
                UPDATE drivers 
                SET full_name = %s, class = %s, experience_years = %s, 
                    salary = %s, bus_id = %s
                WHERE driver_id = %s
                """
                params = (
                    self.name_input.text().strip(),
                    int(self.class_combo.currentText()),
                    self.experience_spin.value(),
                    self.salary_spin.value(),
                    bus_id,
                    self.driver_id,
                )
            else:
                query = """
                INSERT INTO drivers (full_name, class, experience_years, salary, bus_id)
                VALUES (%s, %s, %s, %s, %s)
                """
                params = (
                    self.name_input.text().strip(),
                    int(self.class_combo.currentText()),
                    self.experience_spin.value(),
                    self.salary_spin.value(),
                    bus_id,
                )

            self.db.execute_query(query, params)
            self.accept()

        except Exception as e:
            QMessageBox.critical(
                self, "Ошибка", f"Не удалось сохранить данные: {str(e)}"
            )
