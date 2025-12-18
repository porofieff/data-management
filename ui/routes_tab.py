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
    QTimeEdit,
    QSpinBox,
    QDoubleSpinBox,
    QComboBox,
)
from PyQt5.QtCore import Qt, QTime
from PyQt5.QtGui import QFont
from ui.dialogs.add_route_dialog import AddRouteDialog
from ui.dialogs.edit_route_dialog import EditRouteDialog


class RoutesTab(QWidget):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.init_ui()
        self.refresh_data()

    def init_ui(self):
        layout = QVBoxLayout()

        control_layout = QHBoxLayout()

        self.btn_add = QPushButton("➕ Добавить маршрут")
        self.btn_edit = QPushButton("✏️ Редактировать")
        self.btn_delete = QPushButton("🗑️ Удалить")
        self.btn_find = QPushButton("🔍 Найти")
        self.btn_clear = QPushButton("Очистить")

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Поиск по номеру маршрута...")
        self.search_input.returnPressed.connect(self.search_route)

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
                "Номер маршрута",
                "Начало",
                "Конец",
                "Интервал (мин)",
                "Протяженность (км)",
                "Автобусов",
                "Автобусы",
            ]
        )

        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(5, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(6, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(7, QHeaderView.Stretch)

        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setAlternatingRowColors(True)

        layout.addLayout(control_layout)
        layout.addWidget(self.table)

        edit_group = QWidget()
        edit_layout = QHBoxLayout(edit_group)

        edit_layout.addWidget(QLabel("Изменить протяженность:"))
        self.distance_edit = QDoubleSpinBox()
        self.distance_edit.setRange(0.1, 1000)
        self.distance_edit.setDecimals(1)
        self.distance_edit.setSuffix(" км")
        edit_layout.addWidget(self.distance_edit)

        self.btn_update_distance = QPushButton("Обновить")
        self.btn_update_distance.clicked.connect(self.update_distance)
        edit_layout.addWidget(self.btn_update_distance)

        edit_layout.addStretch()
        layout.addWidget(edit_group)

        self.setLayout(layout)

        self.btn_add.clicked.connect(self.add_route)
        self.btn_edit.clicked.connect(self.edit_route)
        self.btn_delete.clicked.connect(self.delete_route)
        self.btn_find.clicked.connect(self.search_route)
        self.btn_clear.clicked.connect(self.clear_search)

    def refresh_data(self):
        try:
            routes = self.db.get_routes()

            self.table.setRowCount(len(routes))

            for row_idx, route in enumerate(routes):
                self.table.setItem(row_idx, 0, QTableWidgetItem(str(route["route_id"])))
                self.table.setItem(row_idx, 1, QTableWidgetItem(route["route_number"]))
                self.table.setItem(
                    row_idx, 2, QTableWidgetItem(str(route["start_time"]))
                )
                self.table.setItem(row_idx, 3, QTableWidgetItem(str(route["end_time"])))
                self.table.setItem(
                    row_idx, 4, QTableWidgetItem(str(route["interval_minutes"]))
                )
                self.table.setItem(
                    row_idx, 5, QTableWidgetItem(f"{float(route['distance_km']):.1f}")
                )
                self.table.setItem(
                    row_idx, 6, QTableWidgetItem(str(route["buses_count"]))
                )
                self.table.setItem(
                    row_idx, 7, QTableWidgetItem(route["bus_numbers"] or "Нет")
                )

        except Exception as e:
            QMessageBox.critical(
                self, "Ошибка", f"Не удалось загрузить данные: {str(e)}"
            )

    def get_selected_route_id(self):
        selected = self.table.currentRow()
        if selected < 0:
            return None
        return int(self.table.item(selected, 0).text())

    def get_selected_route_info(self):
        selected = self.table.currentRow()
        if selected < 0:
            return None

        return {
            "id": int(self.table.item(selected, 0).text()),
            "number": self.table.item(selected, 1).text(),
            "distance": float(self.table.item(selected, 5).text().replace(" км", "")),
        }

    def add_route(self):
        dialog = AddRouteDialog(self.db)
        if dialog.exec_():
            self.refresh_data()
            QMessageBox.information(self, "Успех", "Маршрут добавлен")

    def edit_route(self):
        route_id = self.get_selected_route_id()
        if route_id is None:
            QMessageBox.warning(self, "Внимание", "Выберите маршрут для редактирования")
            return

        dialog = EditRouteDialog(self.db, route_id)
        if dialog.exec_():
            self.refresh_data()
            QMessageBox.information(self, "Успех", "Данные маршрута обновлены")

    def delete_route(self):
        route_id = self.get_selected_route_id()
        if route_id is None:
            QMessageBox.warning(self, "Внимание", "Выберите маршрут для удаления")
            return

        selected_row = self.table.currentRow()
        route_number = self.table.item(selected_row, 1).text()

        check_query = (
            "SELECT COUNT(*) FROM buses WHERE route_id = %s AND is_active = TRUE"
        )
        check_result = self.db.execute_query(check_query, (route_id,), fetch=True)
        bus_count = check_result[0][0] if check_result else 0

        if bus_count > 0:
            reply = QMessageBox.question(
                self,
                "Маршрут используется",
                f"На маршруте {route_number} закреплено {bus_count} автобусов.\n"
                "При удалении маршрута автобусы будут откреплены от него.\n\n"
                "Продолжить удаление?",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No,
            )

            if reply == QMessageBox.No:
                return

        reply = QMessageBox.question(
            self,
            "Подтверждение удаления",
            f"Вы действительно хотите удалить маршрут {route_number}?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )

        if reply == QMessageBox.Yes:
            try:
                update_buses_query = (
                    "UPDATE buses SET route_id = NULL WHERE route_id = %s"
                )
                self.db.execute_query(update_buses_query, (route_id,))

                delete_query = "DELETE FROM routes WHERE route_id = %s"
                self.db.execute_query(delete_query, (route_id,))

                self.refresh_data()
                QMessageBox.information(self, "Успех", "Маршрут удален")
            except Exception as e:
                QMessageBox.critical(
                    self, "Ошибка", f"Не удалось удалить маршрут: {str(e)}"
                )

    def update_distance(self):
        route_info = self.get_selected_route_info()
        if route_info is None:
            QMessageBox.warning(
                self, "Внимание", "Выберите маршрут для изменения протяженности"
            )
            return

        new_distance = self.distance_edit.value()
        if new_distance <= 0:
            QMessageBox.warning(
                self, "Ошибка", "Протяженность должна быть положительным числом"
            )
            return

        try:
            query = "UPDATE routes SET distance_km = %s WHERE route_id = %s"
            self.db.execute_query(query, (new_distance, route_info["id"]))

            self.refresh_data()
            self.distance_edit.clear()

            QMessageBox.information(
                self,
                "Успех",
                f'Протяженность маршрута {route_info["number"]} изменена на {new_distance} км',
            )
        except Exception as e:
            QMessageBox.critical(
                self, "Ошибка", f"Не удалось обновить протяженность: {str(e)}"
            )

    def search_route(self):
        search_text = self.search_input.text().strip()
        if not search_text:
            self.refresh_data()
            return

        try:
            query = """
            SELECT r.*, 
                   COUNT(b.bus_id) as buses_count,
                   STRING_AGG(b.bus_number, ', ') as bus_numbers
            FROM routes r
            LEFT JOIN buses b ON r.route_id = b.route_id AND b.is_active = TRUE
            WHERE LOWER(r.route_number) LIKE LOWER(%s)
            GROUP BY r.route_id, r.route_number, r.start_time, 
                     r.end_time, r.interval_minutes, r.distance_km
            ORDER BY r.route_number
            """

            search_pattern = f"%{search_text}%"
            routes = self.db.execute_query(query, (search_pattern,), fetch=True)

            self.table.setRowCount(len(routes))
            for row_idx, route in enumerate(routes):
                self.table.setItem(row_idx, 0, QTableWidgetItem(str(route["route_id"])))
                self.table.setItem(row_idx, 1, QTableWidgetItem(route["route_number"]))
                self.table.setItem(
                    row_idx, 2, QTableWidgetItem(str(route["start_time"]))
                )
                self.table.setItem(row_idx, 3, QTableWidgetItem(str(route["end_time"])))
                self.table.setItem(
                    row_idx, 4, QTableWidgetItem(str(route["interval_minutes"]))
                )
                self.table.setItem(
                    row_idx, 5, QTableWidgetItem(f"{float(route['distance_km']):.1f}")
                )
                self.table.setItem(
                    row_idx, 6, QTableWidgetItem(str(route["buses_count"]))
                )
                self.table.setItem(
                    row_idx, 7, QTableWidgetItem(route["bus_numbers"] or "Нет")
                )

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка поиска: {str(e)}")

    def clear_search(self):
        self.search_input.clear()
        self.refresh_data()
