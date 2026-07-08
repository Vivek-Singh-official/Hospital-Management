from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
                             QTableWidget, QTableWidgetItem, QLabel, QLineEdit,
                             QDialog, QFormLayout, QComboBox, QMessageBox, QFrame, QHeaderView)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QIcon

class RoomDialog(QDialog):
    def __init__(self, parent=None, room_data=None):
        super().__init__(parent)
        self.room_data = room_data
        self.setWindowTitle("Add Room" if not room_data else "Edit Room")
        self.setModal(True)
        self.setup_ui()

    def setup_ui(self):
        layout = QFormLayout()
        layout.setSpacing(15)
        
        # Room Number
        self.room_number = QLineEdit()
        self.room_number.setPlaceholderText("Enter room number")
        self.room_number.setStyleSheet("""
            QLineEdit {
                padding: 8px;
                border: 1px solid #ddd;
                border-radius: 4px;
                background: white;
            }
            QLineEdit:focus {
                border: 1px solid #3498db;
            }
        """)
        if self.room_data:
            self.room_number.setText(self.room_data[1])  # room_number is at index 1
        layout.addRow("Room Number:", self.room_number)

        # Room Type
        self.room_type = QComboBox()
        self.room_type.addItems(["General", "Private", "ICU", "Emergency"])
        self.room_type.setStyleSheet("""
            QComboBox {
                padding: 8px;
                border: 1px solid #ddd;
                border-radius: 4px;
                background: white;
            }
            QComboBox:focus {
                border: 1px solid #3498db;
            }
        """)
        if self.room_data:
            self.room_type.setCurrentText(self.room_data[2])  # type is at index 2
        layout.addRow("Room Type:", self.room_type)

        # Status
        self.status = QComboBox()
        self.status.addItems(["Available", "Occupied", "Maintenance"])
        self.status.setStyleSheet("""
            QComboBox {
                padding: 8px;
                border: 1px solid #ddd;
                border-radius: 4px;
                background: white;
            }
            QComboBox:focus {
                border: 1px solid #3498db;
            }
        """)
        if self.room_data:
            self.status.setCurrentText(self.room_data[3])  # status is at index 3
        layout.addRow("Status:", self.status)

        # Buttons
        button_layout = QHBoxLayout()
        save_button = QPushButton("Save")
        save_button.setStyleSheet("""
            QPushButton {
                background-color: #2ecc71;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #27ae60;
            }
        """)
        save_button.clicked.connect(self.accept)
        
        cancel_button = QPushButton("Cancel")
        cancel_button.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
        """)
        cancel_button.clicked.connect(self.reject)
        
        button_layout.addWidget(save_button)
        button_layout.addWidget(cancel_button)
        layout.addRow("", button_layout)

        self.setLayout(layout)

    def get_room_data(self):
        return {
            'room_number': self.room_number.text(),
            'room_type': self.room_type.currentText(),
            'status': self.status.currentText()
        }

class RoomWindow(QWidget):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.setup_ui()
        self.load_rooms()

    def setup_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(20)
        layout.setContentsMargins(20, 20, 20, 20)

        # Header
        header_frame = QFrame()
        header_frame.setStyleSheet("""
            QFrame {
                background-color: #2c3e50;
                border-radius: 8px;
                padding: 15px;
            }
        """)
        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(10, 5, 10, 5)
        
        title = QLabel("Room Management")
        title.setStyleSheet("""
            QLabel {
                color: white;
                font-size: 24px;
                font-weight: bold;
            }
        """)
        title.setAlignment(Qt.AlignCenter)
        header_layout.addWidget(title)
        header_layout.addStretch()
        
        header_frame.setLayout(header_layout)
        layout.addWidget(header_frame)

        # Search bar
        search_frame = QFrame()
        search_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #ddd;
                border-radius: 8px;
                padding: 10px;
            }
        """)
        search_layout = QHBoxLayout()
        search_layout.setContentsMargins(10, 5, 10, 5)
        
        search_icon = QLabel("🔍")
        search_icon.setStyleSheet("font-size: 16px;")
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search rooms...")
        self.search_input.setStyleSheet("""
            QLineEdit {
                padding: 8px;
                border: 1px solid #ddd;
                border-radius: 4px;
                background: white;
                font-size: 14px;
            }
            QLineEdit:focus {
                border: 1px solid #3498db;
            }
        """)
        self.search_input.textChanged.connect(self.search_rooms)
        
        search_layout.addWidget(search_icon)
        search_layout.addWidget(self.search_input)
        search_frame.setLayout(search_layout)
        layout.addWidget(search_frame)

        # Room table
        self.room_table = QTableWidget()
        self.room_table.setStyleSheet("""
            QTableWidget {
                background-color: white;
                border: 1px solid #ddd;
                border-radius: 8px;
                gridline-color: #f0f0f0;
            }
            QTableWidget::item {
                padding: 10px;
                border-bottom: 1px solid #f0f0f0;
            }
            QHeaderView::section {
                background-color: #f8f9fa;
                padding: 10px;
                border: none;
                border-bottom: 2px solid #ddd;
                font-weight: bold;
            }
        """)
        self.room_table.setColumnCount(4)
        self.room_table.setHorizontalHeaderLabels(["ID", "Room Number", "Type", "Status"])
        self.room_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.room_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.room_table.setSelectionMode(QTableWidget.SingleSelection)
        self.room_table.setAlternatingRowColors(True)
        self.room_table.setShowGrid(True)
        self.room_table.setGridStyle(Qt.SolidLine)
        self.room_table.setEditTriggers(QTableWidget.NoEditTriggers)
        layout.addWidget(self.room_table)

        # Buttons
        button_frame = QFrame()
        button_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #ddd;
                border-radius: 8px;
                padding: 10px;
            }
        """)
        button_layout = QHBoxLayout()
        button_layout.setContentsMargins(10, 5, 10, 5)
        
        self.add_button = QPushButton("Add Room")
        self.add_button.setStyleSheet("""
            QPushButton {
                background-color: #2ecc71;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #27ae60;
            }
        """)
        self.add_button.clicked.connect(self.add_room)
        
        self.edit_button = QPushButton("Edit Room")
        self.edit_button.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        self.edit_button.clicked.connect(self.edit_room)
        
        self.delete_button = QPushButton("Delete Room")
        self.delete_button.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
        """)
        self.delete_button.clicked.connect(self.delete_room)
        
        button_layout.addWidget(self.add_button)
        button_layout.addWidget(self.edit_button)
        button_layout.addWidget(self.delete_button)
        button_layout.addStretch()
        
        button_frame.setLayout(button_layout)
        layout.addWidget(button_frame)

        self.setLayout(layout)

    def load_rooms(self):
        rooms = self.db.get_all_rooms()
        self.room_table.setRowCount(len(rooms))
        
        for row, room in enumerate(rooms):
            for col, value in enumerate(room):
                item = QTableWidgetItem(str(value))
                item.setFlags(item.flags() & ~Qt.ItemIsEditable)
                self.room_table.setItem(row, col, item)

        # Set column widths
        self.room_table.setColumnWidth(0, 50)  # ID
        self.room_table.setColumnWidth(1, 100)  # Room Number
        self.room_table.setColumnWidth(2, 100)  # Type

    def search_rooms(self):
        search_term = self.search_input.text()
        rooms = self.db.search_rooms(search_term)
        self.room_table.setRowCount(len(rooms))
        
        for row, room in enumerate(rooms):
            for col, value in enumerate(room):
                item = QTableWidgetItem(str(value))
                item.setFlags(item.flags() & ~Qt.ItemIsEditable)
                self.room_table.setItem(row, col, item)

    def add_room(self):
        dialog = RoomDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            room_data = dialog.get_room_data()
            try:
                self.db.add_room(
                    room_data['room_number'],
                    room_data['room_type'],
                    room_data['status']
                )
                self.load_rooms()
                QMessageBox.information(self, "Success", "Room added successfully!")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to add room: {str(e)}")

    def edit_room(self):
        current_row = self.room_table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Warning", "Please select a room to edit.")
            return

        room_id = int(self.room_table.item(current_row, 0).text())
        room_data = self.db.get_room(room_id)
        
        if room_data:
            dialog = RoomDialog(self, room_data)
            if dialog.exec_() == QDialog.Accepted:
                new_data = dialog.get_room_data()
                try:
                    self.db.update_room(
                        room_id,
                        new_data['room_number'],
                        new_data['room_type'],
                        new_data['status']
                    )
                    self.load_rooms()
                    QMessageBox.information(self, "Success", "Room updated successfully!")
                except Exception as e:
                    QMessageBox.critical(self, "Error", f"Failed to update room: {str(e)}")

    def delete_room(self):
        current_row = self.room_table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Warning", "Please select a room to delete.")
            return

        room_id = int(self.room_table.item(current_row, 0).text())
        room_number = self.room_table.item(current_row, 1).text()
        
        reply = QMessageBox.question(
            self, "Confirm Delete",
            f"Are you sure you want to delete room {room_number}?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            try:
                self.db.delete_room(room_id)
                self.load_rooms()
                QMessageBox.information(self, "Success", "Room deleted successfully!")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to delete room: {str(e)}") 