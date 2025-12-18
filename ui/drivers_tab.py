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
    QLineEdit,
    QComboBox,
)
from PyQt5.QtCore import Qt
from ui.dialogs.add_driver_dialog import AddDriverDialog


class DriversTab(QWidget):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.init_ui()
        self.refresh_data()

    def init_ui(self):
        layout = QVBoxLayout()

        control_layout = QHBoxLayout()

        self.btn_add = QPushButton("➕ Добавить водителя")
        self.btn_edit = QPushButton("✏️ Редактировать")
        self.btn_delete = QPushButton("🗑️ Удалить")
        self.btn_find = QPushButton("🔍 Найти")
        self.btn_clear = QPushButton("Очистить")

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Поиск по ФИО...")
        self.search_input.returnPressed.connect(self.search_driver)

        control_layout.addWidget(self.btn_add)
        control_layout.addWidget(self.btn_edit)
        control_layout.addWidget(self.btn_delete)
        control_layout.addStretch()
        control_layout.addWidget(QLabel("Поиск:"))
        control_layout.addWidget(self.search_input)
        control_layout.addWidget(self.btn_find)
        control_layout.addWidget(self.btn_clear)

        # Таблица
        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels(
            [
                "ID",
                "ФИО",
                "Класс",
                "Стаж (лет)",
                "Оклад, руб.",
                "Автобус",
                "Дата приема",
                "Активен",
            ]
        )

        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(5, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(6, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(7, QHeaderView.ResizeToContents)

        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setAlternatingRowColors(True)

        layout.addLayout(control_layout)
        layout.addWidget(self.table)

        self.setLayout(layout)

        self.btn_add.clicked.connect(self.add_driver)
        self.btn_edit.clicked.connect(self.edit_driver)
        self.btn_delete.clicked.connect(self.delete_driver)
        self.btn_find.clicked.connect(self.search_driver)
        self.btn_clear.clicked.connect(self.clear_search)

    def refresh_data(self):
        try:
            drivers = self.db.get_drivers()

            self.table.setRowCount(len(drivers))

            for row_idx, driver in enumerate(drivers):
                self.table.setItem(
                    row_idx, 0, QTableWidgetItem(str(driver["driver_id"]))
                )
                self.table.setItem(row_idx, 1, QTableWidgetItem(driver["full_name"]))
                self.table.setItem(row_idx, 2, QTableWidgetItem(str(driver["class"])))
                self.table.setItem(
                    row_idx, 3, QTableWidgetItem(str(driver["experience_years"]))
                )
                self.table.setItem(
                    row_idx,
                    4,
                    QTableWidgetItem(
                        f"{float(driver['salary']):,.2f}".replace(",", " ")
                    ),
                )
                self.table.setItem(row_idx, 5, QTableWidgetItem(driver["bus_info"]))
                self.table.setItem(
                    row_idx, 6, QTableWidgetItem(str(driver["hire_date"]))
                )
                self.table.setItem(
                    row_idx, 7, QTableWidgetItem("Да" if driver["is_active"] else "Нет")
                )

        except Exception as e:
            QMessageBox.critical(
                self, "Ошибка", f"Не удалось загрузить данные: {str(e)}"
            )

    def get_selected_driver_id(self):
        selected = self.table.currentRow()
        if selected < 0:
            return None
        return int(self.table.item(selected, 0).text())

    def add_driver(self):
        dialog = AddDriverDialog(self.db)
        if dialog.exec_():
            self.refresh_data()
            QMessageBox.information(self, "Успех", "Водитель добавлен")

    def edit_driver(self):
        driver_id = self.get_selected_driver_id()
        if driver_id is None:
            QMessageBox.warning(
                self, "Внимание", "Выберите водителя для редактирования"
            )
            return

        dialog = AddDriverDialog(self.db, driver_id)
        if dialog.exec_():
            self.refresh_data()
            QMessageBox.information(self, "Успех", "Данные водителя обновлены")

    def delete_driver(self):
        driver_id = self.get_selected_driver_id()
        if driver_id is None:
            QMessageBox.warning(self, "Внимание", "Выберите водителя для удаления")
            return

        selected_row = self.table.currentRow()
        driver_name = self.table.item(selected_row, 1).text()

        reply = QMessageBox.question(
            self,
            "Подтверждение",
            f"Вы действительно хотите удалить водителя {driver_name}?\n\n"
            "Примечание: запись будет помечена как неактивная, но останется в базе.",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )

        if reply == QMessageBox.Yes:
            try:
                query = "UPDATE drivers SET is_active = FALSE WHERE driver_id = %s"
                self.db.execute_query(query, (driver_id,))
                self.refresh_data()
                QMessageBox.information(self, "Успех", "Водитель удален")
            except Exception as e:
                QMessageBox.critical(
                    self, "Ошибка", f"Не удалось удалить водителя: {str(e)}"
                )

    def search_driver(self):
        search_text = self.search_input.text().strip()
        if not search_text:
            self.refresh_data()
            return

        try:
            query = """
            SELECT d.*, b.bus_number,
                   COALESCE(b.bus_number, 'Не назначен') as bus_info
            FROM drivers d
            LEFT JOIN buses b ON d.bus_id = b.bus_id
            WHERE d.is_active = TRUE 
            AND (LOWER(d.full_name) LIKE LOWER(%s) 
                 OR CAST(d.driver_id AS TEXT) LIKE %s)
            ORDER BY d.full_name
            """

            search_pattern = f"%{search_text}%"
            drivers = self.db.execute_query(
                query, (search_pattern, search_pattern), fetch=True
            )

            self.table.setRowCount(len(drivers))
            for row_idx, driver in enumerate(drivers):
                self.table.setItem(
                    row_idx, 0, QTableWidgetItem(str(driver["driver_id"]))
                )
                self.table.setItem(row_idx, 1, QTableWidgetItem(driver["full_name"]))
                self.table.setItem(row_idx, 2, QTableWidgetItem(str(driver["class"])))
                self.table.setItem(
                    row_idx, 3, QTableWidgetItem(str(driver["experience_years"]))
                )
                self.table.setItem(
                    row_idx,
                    4,
                    QTableWidgetItem(
                        f"{float(driver['salary']):,.2f}".replace(",", " ")
                    ),
                )
                self.table.setItem(row_idx, 5, QTableWidgetItem(driver["bus_info"]))
                self.table.setItem(
                    row_idx, 6, QTableWidgetItem(str(driver["hire_date"]))
                )
                self.table.setItem(
                    row_idx, 7, QTableWidgetItem("Да" if driver["is_active"] else "Нет")
                )

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка поиска: {str(e)}")

    def clear_search(self):
        self.search_input.clear()
        self.refresh_data()
