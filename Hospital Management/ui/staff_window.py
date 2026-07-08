from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QPushButton, QTableWidget, QTableWidgetItem,
                             QMessageBox, QDialog, QFormLayout, QComboBox,
                             QDateEdit, QSpinBox, QHeaderView, QFrame)
from PyQt5.QtCore import Qt, QDate
from PyQt5.QtGui import QFont
from datetime import datetime

class StaffDialog(QDialog):
    def __init__(self, parent=None, staff_data=None):
        super().__init__(parent)
        self.db = parent.db
        self.staff_data = staff_data
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle('Add Staff Member' if not self.staff_data else 'Edit Staff Member')
        self.setFixedWidth(500)
        self.setStyleSheet("""
            QDialog {
                background-color: #f0f0f0;
            }
            QLabel {
                color: #333;
                font-size: 16px;
            }
            QLineEdit, QComboBox, QDateEdit, QSpinBox {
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
        self.name_input.setPlaceholderText('Enter full name')
        layout.addRow('Name:', self.name_input)

        # Role
        self.role_input = QComboBox()
        self.role_input.addItems(['Nurse', 'Receptionist', 'Lab Technician', 'Pharmacist', 'Administrator'])
        layout.addRow('Role:', self.role_input)

        # Department
        self.department_input = QComboBox()
        self.department_input.addItems(['Emergency', 'ICU', 'OPD', 'Laboratory', 'Pharmacy', 'Administration'])
        layout.addRow('Department:', self.department_input)

        # Contact
        self.contact_input = QLineEdit()
        self.contact_input.setPlaceholderText('Enter contact number')
        layout.addRow('Contact:', self.contact_input)

        # Email
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText('Enter email address')
        layout.addRow('Email:', self.email_input)

        # Join Date
        self.join_date_input = QDateEdit()
        self.join_date_input.setCalendarPopup(True)
        self.join_date_input.setDate(QDate.currentDate())
        layout.addRow('Join Date:', self.join_date_input)

        # Salary
        self.salary_input = QSpinBox()
        self.salary_input.setRange(0, 1000000)
        self.salary_input.setSingleStep(1000)
        self.salary_input.setPrefix('$ ')
        layout.addRow('Salary:', self.salary_input)

        # Status
        self.status_input = QComboBox()
        self.status_input.addItems(['Active', 'On Leave', 'Terminated'])
        layout.addRow('Status:', self.status_input)

        # Buttons
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)
        
        save_btn = QPushButton('Save')
        save_btn.setStyleSheet('background-color: #4CAF50;')
        save_btn.clicked.connect(self.accept)
        
        cancel_btn = QPushButton('Cancel')
        cancel_btn.setStyleSheet('background-color: #f44336;')
        cancel_btn.clicked.connect(self.reject)
        
        button_layout.addWidget(save_btn)
        button_layout.addWidget(cancel_btn)
        layout.addRow('', button_layout)

        # Set values if editing
        if self.staff_data:
            self.name_input.setText(self.staff_data[1])
            self.role_input.setCurrentText(self.staff_data[2])
            self.department_input.setCurrentText(self.staff_data[3])
            self.contact_input.setText(self.staff_data[4])
            self.email_input.setText(self.staff_data[5])
            join_date = QDate.fromString(self.staff_data[6], 'yyyy-MM-dd')
            self.join_date_input.setDate(join_date)
            self.salary_input.setValue(int(self.staff_data[7]))
            self.status_input.setCurrentText(self.staff_data[8])

        self.setLayout(layout)

    def get_staff_data(self):
        return {
            'name': self.name_input.text(),
            'role': self.role_input.currentText(),
            'department': self.department_input.currentText(),
            'contact': self.contact_input.text(),
            'email': self.email_input.text(),
            'join_date': self.join_date_input.date().toString('yyyy-MM-dd'),
            'salary': self.salary_input.value(),
            'status': self.status_input.currentText()
        }

class StaffWindow(QWidget):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.init_ui()
        self.load_staff()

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
        
        title = QLabel("Staff Management")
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
        self.search_input.setPlaceholderText("Search staff members...")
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
        self.search_input.textChanged.connect(self.search_staff)
        
        search_layout.addWidget(search_icon)
        search_layout.addWidget(self.search_input)
        search_frame.setLayout(search_layout)
        layout.addWidget(search_frame)

        # Staff Table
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
        self.table.setColumnCount(9)
        self.table.setHorizontalHeaderLabels([
            'ID', 'Name', 'Role', 'Department', 'Contact',
            'Email', 'Join Date', 'Salary', 'Status'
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
        
        add_btn = QPushButton('Add New Staff')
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
        add_btn.clicked.connect(self.add_staff)
        
        edit_btn = QPushButton('Edit Staff')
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
        edit_btn.clicked.connect(self.edit_staff)
        
        delete_btn = QPushButton('Delete Staff')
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
        delete_btn.clicked.connect(self.delete_staff)
        
        button_layout.addWidget(add_btn)
        button_layout.addWidget(edit_btn)
        button_layout.addWidget(delete_btn)
        button_layout.addStretch()
        
        button_frame.setLayout(button_layout)
        layout.addWidget(button_frame)

        self.setLayout(layout)

    def load_staff(self):
        staff = self.db.get_all_staff()
        self.table.setRowCount(len(staff))
        for i, member in enumerate(staff):
            for j, value in enumerate(member):
                if j == 7:  # Salary column
                    value = f'$ {value:,.2f}'
                item = QTableWidgetItem(str(value))
                self.table.setItem(i, j, item)

    def add_staff(self):
        dialog = StaffDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            data = dialog.get_staff_data()
            try:
                self.db.add_staff(
                    data['name'], data['role'], data['department'],
                    data['contact'], data['email'], data['join_date'],
                    data['salary'], data['status']
                )
                self.load_staff()
                QMessageBox.information(self, 'Success', 'Staff member added successfully!')
            except Exception as e:
                QMessageBox.critical(self, 'Error', f'Failed to add staff member: {str(e)}')

    def edit_staff(self):
        current_row = self.table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, 'Warning', 'Please select a staff member to edit.')
            return

        staff_id = int(self.table.item(current_row, 0).text())
        staff_data = self.db.get_staff(staff_id)
        
        dialog = StaffDialog(self, staff_data)
        if dialog.exec_() == QDialog.Accepted:
            data = dialog.get_staff_data()
            try:
                self.db.update_staff(
                    staff_id, data['name'], data['role'], data['department'],
                    data['contact'], data['email'], data['join_date'],
                    data['salary'], data['status']
                )
                self.load_staff()
                QMessageBox.information(self, 'Success', 'Staff member updated successfully!')
            except Exception as e:
                QMessageBox.critical(self, 'Error', f'Failed to update staff member: {str(e)}')

    def delete_staff(self):
        current_row = self.table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, 'Warning', 'Please select a staff member to delete.')
            return

        staff_id = int(self.table.item(current_row, 0).text())
        staff_name = self.table.item(current_row, 1).text()

        reply = QMessageBox.question(
            self, 'Confirm Delete',
            f'Are you sure you want to delete staff member {staff_name}?',
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            try:
                self.db.delete_staff(staff_id)
                self.load_staff()
                QMessageBox.information(self, 'Success', 'Staff member deleted successfully!')
            except Exception as e:
                QMessageBox.critical(self, 'Error', f'Failed to delete staff member: {str(e)}')

    def search_staff(self):
        query = self.search_input.text()
        if query:
            staff = self.db.search_staff(query)
        else:
            staff = self.db.get_all_staff()

        self.table.setRowCount(len(staff))
        for i, member in enumerate(staff):
            for j, value in enumerate(member):
                if j == 7:  # Salary column
                    value = f'$ {value:,.2f}'
                item = QTableWidgetItem(str(value))
                self.table.setItem(i, j, item) 