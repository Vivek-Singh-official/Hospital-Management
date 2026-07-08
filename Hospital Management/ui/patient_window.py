from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QPushButton, QTableWidget, QTableWidgetItem,
                             QMessageBox, QDialog, QFormLayout, QComboBox,
                             QSpinBox, QTextEdit, QHeaderView, QFrame)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QIcon

class PatientDialog(QDialog):
    def __init__(self, parent=None, patient_data=None):
        super().__init__(parent)
        self.db = parent.db
        self.patient_data = patient_data
        self.setWindowTitle("Add Patient" if not patient_data else "Edit Patient")
        self.setModal(True)
        self.setup_ui()

    def setup_ui(self):
        layout = QFormLayout()
        layout.setSpacing(15)
        
        # Name
        self.name = QLineEdit()
        self.name.setPlaceholderText("Enter patient name")
        self.name.setStyleSheet("""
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
        if self.patient_data:
            self.name.setText(self.patient_data[1])  # name is at index 1
        layout.addRow("Name:", self.name)

        # Age
        self.age = QLineEdit()
        self.age.setPlaceholderText("Enter patient age")
        self.age.setStyleSheet("""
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
        if self.patient_data:
            self.age.setText(str(self.patient_data[2]))  # age is at index 2
        layout.addRow("Age:", self.age)

        # Gender
        self.gender = QComboBox()
        self.gender.addItems(["Male", "Female", "Other"])
        self.gender.setStyleSheet("""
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
        if self.patient_data:
            self.gender.setCurrentText(self.patient_data[3])  # gender is at index 3
        layout.addRow("Gender:", self.gender)

        # Contact
        self.contact = QLineEdit()
        self.contact.setPlaceholderText("Enter contact number")
        self.contact.setStyleSheet("""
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
        if self.patient_data:
            self.contact.setText(self.patient_data[4])  # contact is at index 4
        layout.addRow("Contact:", self.contact)

        # Address
        self.address = QLineEdit()
        self.address.setPlaceholderText("Enter patient address")
        self.address.setStyleSheet("""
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
        if self.patient_data:
            self.address.setText(self.patient_data[5])  # address is at index 5
        layout.addRow("Address:", self.address)

        # Medical History
        self.medical_history = QLineEdit()
        self.medical_history.setPlaceholderText("Enter medical history")
        self.medical_history.setStyleSheet("""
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
        if self.patient_data:
            self.medical_history.setText(self.patient_data[6])  # medical_history is at index 6
        layout.addRow("Medical History:", self.medical_history)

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

    def get_patient_data(self):
        return {
            'name': self.name.text(),
            'age': int(self.age.text()),
            'gender': self.gender.currentText(),
            'contact': self.contact.text(),
            'address': self.address.text(),
            'medical_history': self.medical_history.text()
        }

class PatientWindow(QWidget):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.setup_ui()
        self.load_patients()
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
        
        title = QLabel("Patient Management")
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
        self.search_input.setPlaceholderText("Search patients...")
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
        self.search_input.textChanged.connect(self.search_patients)
        
        search_layout.addWidget(search_icon)
        search_layout.addWidget(self.search_input)
        search_frame.setLayout(search_layout)
        layout.addWidget(search_frame)

        # Patient table
        self.patient_table = QTableWidget()
        self.patient_table.setStyleSheet("""
            QTableWidget {
                background-color: white;
                border: 1px solid #ddd;
                border-radius: 8px;
                gridline-color: #f0f0f0;
            }
            QTableWidget::item {
                padding: 8px;
                border-bottom: 1px solid #f0f0f0;
            }
            QHeaderView::section {
                background-color: #f8f9fa;
                padding: 8px;
                border: none;
                border-bottom: 2px solid #ddd;
                font-weight: bold;
            }
        """)
        self.patient_table.setColumnCount(7)
        self.patient_table.setHorizontalHeaderLabels(["ID", "Name", "Age", "Gender", "Contact", "Address", "Medical History"])
        self.patient_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.patient_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.patient_table.setSelectionMode(QTableWidget.SingleSelection)
        layout.addWidget(self.patient_table)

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
        
        self.add_button = QPushButton("Add Patient")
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
        self.add_button.clicked.connect(self.add_patient)
        
        self.edit_button = QPushButton("Edit Patient")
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
        self.edit_button.clicked.connect(self.edit_patient)
        
        self.delete_button = QPushButton("Delete Patient")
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
        self.delete_button.clicked.connect(self.delete_patient)
        
        button_layout.addWidget(self.add_button)
        button_layout.addWidget(self.edit_button)
        button_layout.addWidget(self.delete_button)
        button_layout.addStretch()
        
        button_frame.setLayout(button_layout)
        layout.addWidget(button_frame)

        self.setLayout(layout)

    def load_patients(self):
        patients = self.db.get_all_patients()
        self.patient_table.setRowCount(len(patients))
        
        for row, patient in enumerate(patients):
            for col, value in enumerate(patient):
                item = QTableWidgetItem(str(value))
                item.setFlags(item.flags() & ~Qt.ItemIsEditable)
                self.patient_table.setItem(row, col, item)

        # Adjust column widths
        self.patient_table.setColumnWidth(0, 50)  # ID
        self.patient_table.setColumnWidth(1, 150)  # Name
        self.patient_table.setColumnWidth(2, 50)   # Age
        self.patient_table.setColumnWidth(3, 80)   # Gender
        self.patient_table.setColumnWidth(4, 100)  # Contact
        self.patient_table.setColumnWidth(5, 200)  # Address
        self.patient_table.setColumnWidth(6, 200)  # Medical History

    def search_patients(self):
        search_term = self.search_input.text()
        patients = self.db.search_patients(search_term)
        self.patient_table.setRowCount(len(patients))
        
        for row, patient in enumerate(patients):
            for col, value in enumerate(patient):
                item = QTableWidgetItem(str(value))
                item.setFlags(item.flags() & ~Qt.ItemIsEditable)
                self.patient_table.setItem(row, col, item)

    def add_patient(self):
        dialog = PatientDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            patient_data = dialog.get_patient_data()
            try:
                self.db.add_patient(
                    patient_data['name'],
                    patient_data['age'],
                    patient_data['gender'],
                    patient_data['contact'],
                    patient_data['address'],
                    patient_data['medical_history']
                )
                self.load_patients()
                QMessageBox.information(self, "Success", "Patient added successfully!")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to add patient: {str(e)}")

    def edit_patient(self):
        current_row = self.patient_table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Warning", "Please select a patient to edit.")
            return

        patient_id = int(self.patient_table.item(current_row, 0).text())
        patient_data = self.db.get_patient(patient_id)
        
        if patient_data:
            dialog = PatientDialog(self, patient_data)
            if dialog.exec_() == QDialog.Accepted:
                new_data = dialog.get_patient_data()
                try:
                    self.db.update_patient(
                        patient_id,
                        new_data['name'],
                        new_data['age'],
                        new_data['gender'],
                        new_data['contact'],
                        new_data['address'],
                        new_data['medical_history']
                    )
                    self.load_patients()
                    QMessageBox.information(self, "Success", "Patient updated successfully!")
                except Exception as e:
                    QMessageBox.critical(self, "Error", f"Failed to update patient: {str(e)}")

    def delete_patient(self):
        current_row = self.patient_table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Warning", "Please select a patient to delete.")
            return

        patient_id = int(self.patient_table.item(current_row, 0).text())
        patient_name = self.patient_table.item(current_row, 1).text()
        
        reply = QMessageBox.question(
            self, "Confirm Delete",
            f"Are you sure you want to delete patient {patient_name}?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            try:
                self.db.delete_patient(patient_id)
                self.load_patients()
                QMessageBox.information(self, "Success", "Patient deleted successfully!")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to delete patient: {str(e)}") 