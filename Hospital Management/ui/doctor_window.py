from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QPushButton, QTableWidget, QTableWidgetItem,
                             QMessageBox, QDialog, QFormLayout, QComboBox,
                             QTextEdit, QHeaderView, QFrame)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont

class DoctorDialog(QDialog):
    def __init__(self, parent=None, doctor_data=None):
        super().__init__(parent)
        self.doctor_data = doctor_data
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle('Add Doctor' if not self.doctor_data else 'Edit Doctor')
        self.setFixedWidth(500)
        self.setStyleSheet("""
            QDialog {
                background-color: #f0f0f0;
            }
            QLabel {
                color: #333;
                font-size: 16px;
            }
            QLineEdit, QComboBox, QTextEdit {
                padding: 10px;
                border: 1px solid #ddd;
                border-radius: 4px;
                background-color: white;
                font-size: 16px;
            }
            QPushButton {
                padding: 12px 24px;
                color: white;
                border: none;
                border-radius: 4px;
                font-size: 16px;
                min-width: 120px;
            }
            QPushButton:hover {
                opacity: 0.9;
            }
        """)

        layout = QFormLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)

        # Name
        self.name_input = QLineEdit()
        layout.addRow('Name:', self.name_input)

        # Specialty
        self.specialty_input = QComboBox()
        self.specialty_input.addItems([
            'Cardiology', 'Neurology', 'Pediatrics', 'Orthopedics',
            'Dermatology', 'Ophthalmology', 'ENT', 'General Medicine'
        ])
        layout.addRow('Specialty:', self.specialty_input)

        # Contact
        self.contact_input = QLineEdit()
        layout.addRow('Contact:', self.contact_input)

        # Schedule
        self.schedule_input = QTextEdit()
        self.schedule_input.setMaximumHeight(100)
        self.schedule_input.setPlaceholderText('Enter schedule details...')
        layout.addRow('Schedule:', self.schedule_input)

        # Buttons
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)
        
        save_btn = QPushButton('Save')
        save_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
            }
        """)
        save_btn.clicked.connect(self.accept)
        
        cancel_btn = QPushButton('Cancel')
        cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #f44336;
            }
        """)
        cancel_btn.clicked.connect(self.reject)
        
        button_layout.addWidget(save_btn)
        button_layout.addWidget(cancel_btn)
        layout.addRow('', button_layout)

        # Set values if editing
        if self.doctor_data:
            self.name_input.setText(self.doctor_data[1])
            self.specialty_input.setCurrentText(self.doctor_data[2])
            self.contact_input.setText(self.doctor_data[3])
            self.schedule_input.setText(self.doctor_data[4] or '')

        self.setLayout(layout)

    def get_doctor_data(self):
        return {
            'name': self.name_input.text(),
            'specialty': self.specialty_input.currentText(),
            'contact': self.contact_input.text(),
            'schedule': self.schedule_input.toPlainText()
        }

class DoctorWindow(QWidget):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.init_ui()
        self.load_doctors()
        # Set global style for message boxes
        self.setStyleSheet("""
            QMessageBox {
                background-color: #f0f0f0;
            }
            QMessageBox QLabel {
                color: #333;
                font-size: 16px;
            }
            QMessageBox QPushButton {
                padding: 10px 20px;
                background-color: #2196F3;
                color: white;
                border: none;
                border-radius: 4px;
                font-size: 16px;
                min-width: 100px;
            }
            QMessageBox QPushButton:hover {
                background-color: #1976D2;
            }
            QMessageBox QPushButton[text="Yes"] {
                background-color: #4CAF50;
            }
            QMessageBox QPushButton[text="Yes"]:hover {
                background-color: #45a049;
            }
            QMessageBox QPushButton[text="No"] {
                background-color: #f44336;
            }
            QMessageBox QPushButton[text="No"]:hover {
                background-color: #da190b;
            }
        """)

    def init_ui(self):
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
        
        title = QLabel("Doctor Management")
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

        # Search Bar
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
        self.search_input.setPlaceholderText("Search doctors...")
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
        self.search_input.textChanged.connect(self.search_doctors)
        
        search_layout.addWidget(search_icon)
        search_layout.addWidget(self.search_input)
        search_frame.setLayout(search_layout)
        layout.addWidget(search_frame)

        # Doctor Table
        self.table = QTableWidget()
        self.table.setStyleSheet("""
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
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels([
            'ID', 'Name', 'Specialty', 'Contact', 'Schedule', 'Status'
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        self.table.setAlternatingRowColors(True)
        self.table.setShowGrid(True)
        self.table.setGridStyle(Qt.SolidLine)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        layout.addWidget(self.table)

        # Action Buttons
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
        
        add_btn = QPushButton('Add New Doctor')
        add_btn.setStyleSheet("""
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
        add_btn.clicked.connect(self.add_doctor)
        
        edit_btn = QPushButton('Edit Doctor')
        edit_btn.setStyleSheet("""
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
        edit_btn.clicked.connect(self.edit_doctor)
        
        delete_btn = QPushButton('Delete Doctor')
        delete_btn.setStyleSheet("""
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
        delete_btn.clicked.connect(self.delete_doctor)
        
        button_layout.addWidget(add_btn)
        button_layout.addWidget(edit_btn)
        button_layout.addWidget(delete_btn)
        button_layout.addStretch()
        
        button_frame.setLayout(button_layout)
        layout.addWidget(button_frame)

        self.setLayout(layout)
        self.setStyleSheet("""
            QWidget {
                background-color: white;
            }
        """)

    def load_doctors(self):
        doctors = self.db.get_all_doctors()
        self.table.setRowCount(len(doctors))
        for i, doctor in enumerate(doctors):
            for j, value in enumerate(doctor):
                item = QTableWidgetItem(str(value))
                item.setFlags(item.flags() & ~Qt.ItemIsEditable)
                self.table.setItem(i, j, item)

    def add_doctor(self):
        dialog = DoctorDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            data = dialog.get_doctor_data()
            try:
                self.db.add_doctor(**data)
                self.load_doctors()
                msg = QMessageBox(self)
                msg.setIcon(QMessageBox.Information)
                msg.setWindowTitle('Success')
                msg.setText('Doctor added successfully!')
                msg.exec_()
            except Exception as e:
                msg = QMessageBox(self)
                msg.setIcon(QMessageBox.Critical)
                msg.setWindowTitle('Error')
                msg.setText(f'Failed to add doctor: {str(e)}')
                msg.exec_()

    def edit_doctor(self):
        current_row = self.table.currentRow()
        if current_row < 0:
            msg = QMessageBox(self)
            msg.setIcon(QMessageBox.Warning)
            msg.setWindowTitle('Warning')
            msg.setText('Please select a doctor to edit.')
            msg.exec_()
            return

        doctor_id = int(self.table.item(current_row, 0).text())
        doctor_data = self.db.get_doctor(doctor_id)
        
        dialog = DoctorDialog(self, doctor_data)
        if dialog.exec_() == QDialog.Accepted:
            data = dialog.get_doctor_data()
            try:
                self.db.update_doctor(doctor_id, **data)
                self.load_doctors()
                msg = QMessageBox(self)
                msg.setIcon(QMessageBox.Information)
                msg.setWindowTitle('Success')
                msg.setText('Doctor updated successfully!')
                msg.exec_()
            except Exception as e:
                msg = QMessageBox(self)
                msg.setIcon(QMessageBox.Critical)
                msg.setWindowTitle('Error')
                msg.setText(f'Failed to update doctor: {str(e)}')
                msg.exec_()

    def delete_doctor(self):
        current_row = self.table.currentRow()
        if current_row < 0:
            msg = QMessageBox(self)
            msg.setIcon(QMessageBox.Warning)
            msg.setWindowTitle('Warning')
            msg.setText('Please select a doctor to delete.')
            msg.exec_()
            return

        doctor_id = int(self.table.item(current_row, 0).text())
        doctor_name = self.table.item(current_row, 1).text()

        msg = QMessageBox(self)
        msg.setIcon(QMessageBox.Question)
        msg.setWindowTitle('Confirm Delete')
        msg.setText(f'Are you sure you want to delete doctor {doctor_name}?')
        msg.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
        msg.setDefaultButton(QMessageBox.No)
        
        # Get the buttons and set their text
        yes_button = msg.button(QMessageBox.Yes)
        no_button = msg.button(QMessageBox.No)
        if yes_button:
            yes_button.setText("Yes")
        if no_button:
            no_button.setText("No")
        
        if msg.exec_() == QMessageBox.Yes:
            try:
                self.db.delete_doctor(doctor_id)
                self.load_doctors()
                msg = QMessageBox(self)
                msg.setIcon(QMessageBox.Information)
                msg.setWindowTitle('Success')
                msg.setText('Doctor deleted successfully!')
                msg.exec_()
            except Exception as e:
                msg = QMessageBox(self)
                msg.setIcon(QMessageBox.Critical)
                msg.setWindowTitle('Error')
                msg.setText(f'Failed to delete doctor: {str(e)}')
                msg.exec_()

    def search_doctors(self):
        query = self.search_input.text()
        if query:
            doctors = self.db.search_doctors(query)
        else:
            doctors = self.db.get_all_doctors()

        self.table.setRowCount(len(doctors))
        for i, doctor in enumerate(doctors):
            for j, value in enumerate(doctor):
                item = QTableWidgetItem(str(value))
                item.setFlags(item.flags() & ~Qt.ItemIsEditable)
                self.table.setItem(i, j, item) 