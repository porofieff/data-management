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
)
from PyQt5.QtCore import Qt
from ui.dialogs.add_bus_dialog import AddBusDialog


class BusesTab(QWidget):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.init_ui()
        self.refresh_data()

    def init_ui(self):
        layout = QVBoxLayout()

        control_layout = QHBoxLayout()

        self.btn_add = QPushButton("➕ Добавить автобус")
        self.btn_edit = QPushButton("✏️ Редактировать")
        self.btn_delete = QPushButton("🗑️ Списать")
        self.btn_find = QPushButton("🔍 Найти")
        self.btn_clear = QPushButton("Очистить")

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Поиск по номеру...")
        self.search_input.returnPressed.connect(self.search_bus)

        control_layout.addWidget(self.btn_add)
        control_layout.addWidget(self.btn_edit)
        control_layout.addWidget(self.btn_delete)
        control_layout.addStretch()
        control_layout.addWidget(QLabel("Поиск:"))
        control_layout.addWidget(self.search_input)
        control_layout.addWidget(self.btn_find)
        control_layout.addWidget(self.btn_clear)

        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels(
            [
                "ID",
                "Номер",
                "Тип",
                "Вместимость",
                "Маршрут",
                "Водитель",
                "Статус",
                "Автобусов на маршруте",
            ]
        )

        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.Stretch)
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

        self.btn_add.clicked.connect(self.add_bus)
        self.btn_edit.clicked.connect(self.edit_bus)
        self.btn_delete.clicked.connect(self.delete_bus)
        self.btn_find.clicked.connect(self.search_bus)
        self.btn_clear.clicked.connect(self.clear_search)

    def refresh_data(self):
        try:
            print("🔄 Загружаю данные об автобусах...")
            buses = self.db.get_buses()
            print(f"📊 Получено {len(buses)} автобусов из базы данных")

            if not buses:
                QMessageBox.warning(
                    self, "Внимание", "Нет данных об автобусах в базе данных"
                )
                return

            self.table.setRowCount(len(buses))

            for row_idx, bus in enumerate(buses):
                self.table.setItem(row_idx, 0, QTableWidgetItem(str(bus["bus_id"])))
                self.table.setItem(row_idx, 1, QTableWidgetItem(bus["bus_number"]))
                self.table.setItem(row_idx, 2, QTableWidgetItem(bus["type_name"]))
                self.table.setItem(row_idx, 3, QTableWidgetItem(str(bus["capacity"])))

                route_info = bus.get("route_info", "Не назначен")
                self.table.setItem(row_idx, 4, QTableWidgetItem(route_info))

                driver_name = bus.get("driver_name", "Не назначен")
                self.table.setItem(row_idx, 5, QTableWidgetItem(driver_name))

                status = "Активен" if bus.get("is_active", True) else "Списан"
                self.table.setItem(row_idx, 6, QTableWidgetItem(status))

                if bus.get("route_id"):
                    try:
                        count_query = "SELECT COUNT(*) FROM buses WHERE route_id = %s AND is_active = TRUE"
                        count_result = self.db.execute_query(
                            count_query, (bus["route_id"],), fetch=True
                        )
                        route_count = count_result[0][0] if count_result else 0
                        self.table.setItem(
                            row_idx, 7, QTableWidgetItem(str(route_count))
                        )
                    except:
                        self.table.setItem(row_idx, 7, QTableWidgetItem("Ошибка"))
                else:
                    self.table.setItem(row_idx, 7, QTableWidgetItem("0"))

            print(f"✅ Данные об автобусах загружены: {len(buses)} записей")

        except Exception as e:
            error_msg = f"Не удалось загрузить данные: {str(e)}"
            print(f"❌ {error_msg}")
            QMessageBox.critical(self, "Ошибка", error_msg)

    def get_selected_bus_id(self):
        selected = self.table.currentRow()
        if selected < 0:
            return None
        return int(self.table.item(selected, 0).text())

    def add_bus(self):
        dialog = AddBusDialog(self.db)
        if dialog.exec_():
            self.refresh_data()
            QMessageBox.information(self, "Успех", "Автобус добавлен")

    def edit_bus(self):
        bus_id = self.get_selected_bus_id()
        if bus_id is None:
            QMessageBox.warning(self, "Внимание", "Выберите автобус для редактирования")
            return

        dialog = AddBusDialog(self.db, bus_id)
        if dialog.exec_():
            self.refresh_data()
            QMessageBox.information(self, "Успех", "Данные автобуса обновлены")

    def delete_bus(self):
        bus_id = self.get_selected_bus_id()
        if bus_id is None:
            QMessageBox.warning(self, "Внимание", "Выберите автобус для списания")
            return

        selected_row = self.table.currentRow()
        bus_number = self.table.item(selected_row, 1).text()

        check_query = (
            "SELECT driver_id FROM drivers WHERE bus_id = %s AND is_active = TRUE"
        )
        check_result = self.db.execute_query(check_query, (bus_id,), fetch=True)

        if check_result:
            driver_query = "SELECT full_name FROM drivers WHERE driver_id = %s"
            driver_name = self.db.execute_query(
                driver_query, (check_result[0]["driver_id"],), fetch=True
            )[0]["full_name"]

            QMessageBox.warning(
                self,
                "Невозможно списать",
                f"Автобус {bus_number} закреплен за водителем {driver_name}.\n"
                f"Сначала открепите водителя от автобуса.",
            )
            return

        reply = QMessageBox.question(
            self,
            "Подтверждение списания",
            f"Вы действительно хотите списать автобус {bus_number}?\n\n"
            "Примечание: автобус будет помечен как неактивный.",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )

        if reply == QMessageBox.Yes:
            try:
                query = "UPDATE buses SET is_active = FALSE WHERE bus_id = %s"
                self.db.execute_query(query, (bus_id,))
                self.refresh_data()
                QMessageBox.information(self, "Успех", "Автобус списан")
            except Exception as e:
                QMessageBox.critical(
                    self, "Ошибка", f"Не удалось списать автобус: {str(e)}"
                )

    def search_bus(self):
        search_text = self.search_input.text().strip()
        if not search_text:
            self.refresh_data()
            return

        try:
            query = """
            SELECT b.*, bt.type_name, bt.capacity, 
                   r.route_number, COALESCE(r.route_number, 'Не назначен') as route_info,
                   d.full_name as driver_name
            FROM buses b
            JOIN bus_types bt ON b.type_id = bt.type_id
            LEFT JOIN routes r ON b.route_id = r.route_id
            LEFT JOIN drivers d ON b.bus_id = d.bus_id AND d.is_active = TRUE
            WHERE b.is_active = TRUE 
            AND (LOWER(b.bus_number) LIKE LOWER(%s) 
                 OR LOWER(bt.type_name) LIKE LOWER(%s)
                 OR LOWER(r.route_number) LIKE LOWER(%s))
            ORDER BY b.bus_number
            """

            search_pattern = f"%{search_text}%"
            buses = self.db.execute_query(
                query, (search_pattern, search_pattern, search_pattern), fetch=True
            )

            self.table.setRowCount(len(buses))
            for row_idx, bus in enumerate(buses):
                self.table.setItem(row_idx, 0, QTableWidgetItem(str(bus["bus_id"])))
                self.table.setItem(row_idx, 1, QTableWidgetItem(bus["bus_number"]))
                self.table.setItem(row_idx, 2, QTableWidgetItem(bus["type_name"]))
                self.table.setItem(row_idx, 3, QTableWidgetItem(str(bus["capacity"])))
                self.table.setItem(row_idx, 4, QTableWidgetItem(bus["route_info"]))
                self.table.setItem(
                    row_idx, 5, QTableWidgetItem(bus["driver_name"] or "Не назначен")
                )
                self.table.setItem(
                    row_idx,
                    6,
                    QTableWidgetItem("Активен" if bus["is_active"] else "Списан"),
                )

                if bus["route_id"]:
                    count_query = "SELECT COUNT(*) FROM buses WHERE route_id = %s AND is_active = TRUE"
                    count_result = self.db.execute_query(
                        count_query, (bus["route_id"],), fetch=True
                    )
                    route_count = count_result[0][0] if count_result else 0
                    self.table.setItem(row_idx, 7, QTableWidgetItem(str(route_count)))
                else:
                    self.table.setItem(row_idx, 7, QTableWidgetItem("0"))

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка поиска: {str(e)}")

    def clear_search(self):
        self.search_input.clear()
        self.refresh_data()
