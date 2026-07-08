from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QPushButton, QTableWidget, QTableWidgetItem,
                             QMessageBox, QDialog, QFormLayout, QComboBox,
                             QDoubleSpinBox, QHeaderView, QFrame)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from datetime import datetime

class BillDialog(QDialog):
    def __init__(self, parent=None, bill_data=None):
        super().__init__(parent)
        self.db = parent.db
        self.bill_data = bill_data
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle('Add Bill' if not self.bill_data else 'Edit Bill')
        self.setFixedWidth(500)
        self.setStyleSheet("""
            QDialog {
                background-color: #f0f0f0;
            }
            QLabel {
                color: #333;
                font-size: 16px;
            }
            QLineEdit, QComboBox, QDoubleSpinBox {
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

        # Patient Selection
        self.patient_input = QComboBox()
        patients = self.db.get_active_patients()
        for patient in patients:
            self.patient_input.addItem(f"{patient[1]} ({patient[2]})", patient[0])
        layout.addRow('Patient:', self.patient_input)

        # Amount
        self.amount_input = QDoubleSpinBox()
        self.amount_input.setRange(0, 1000000)
        self.amount_input.setDecimals(2)
        self.amount_input.setSingleStep(100)
        self.amount_input.setPrefix('$ ')
        layout.addRow('Amount:', self.amount_input)

        # Status
        self.status_input = QComboBox()
        self.status_input.addItems(['Pending', 'Paid', 'Cancelled'])
        layout.addRow('Status:', self.status_input)

        # Invoice Number (Read-only for editing)
        self.invoice_label = QLabel()
        if self.bill_data:
            self.invoice_label.setText(self.bill_data[4])  # invoice_no
        else:
            self.invoice_label.setText(self.db.generate_invoice_number())
        layout.addRow('Invoice No:', self.invoice_label)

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
        if self.bill_data:
            self.patient_input.setCurrentIndex(self.patient_input.findData(self.bill_data[1]))
            self.amount_input.setValue(float(self.bill_data[2]))
            self.status_input.setCurrentText(self.bill_data[3])

        self.setLayout(layout)

    def get_bill_data(self):
        return {
            'patient_id': self.patient_input.currentData(),
            'amount': self.amount_input.value(),
            'invoice_no': self.invoice_label.text(),
            'status': self.status_input.currentText()
        }

class BillingWindow(QWidget):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.init_ui()
        self.load_bills()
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
        
        title = QLabel("Billing Management")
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
        self.search_input.setPlaceholderText("Search bills...")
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
        self.search_input.textChanged.connect(self.search_bills)
        
        search_layout.addWidget(search_icon)
        search_layout.addWidget(self.search_input)
        search_frame.setLayout(search_layout)
        layout.addWidget(search_frame)

        # Bills Table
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
            'ID', 'Patient', 'Amount', 'Status', 'Invoice No', 'Date'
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
        
        add_btn = QPushButton('Create New Bill')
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
        add_btn.clicked.connect(self.add_bill)
        
        edit_btn = QPushButton('Edit Bill')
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
        edit_btn.clicked.connect(self.edit_bill)
        
        delete_btn = QPushButton('Delete Bill')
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
        delete_btn.clicked.connect(self.delete_bill)
        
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

    def load_bills(self):
        bills = self.db.get_all_bills()
        self.table.setRowCount(len(bills))
        for i, bill in enumerate(bills):
            for j, value in enumerate(bill):
                if j == 2:  # Amount column
                    value = f'$ {value:.2f}'
                elif j == 5:  # Date column
                    value = datetime.strptime(value, '%Y-%m-%d %H:%M:%S').strftime('%Y-%m-%d %H:%M')
                item = QTableWidgetItem(str(value))
                item.setFlags(item.flags() & ~Qt.ItemIsEditable)
                self.table.setItem(i, j, item)

    def add_bill(self):
        dialog = BillDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            data = dialog.get_bill_data()
            try:
                self.db.add_bill(data['patient_id'], data['amount'], data['invoice_no'])
                self.load_bills()
                msg = QMessageBox(self)
                msg.setIcon(QMessageBox.Information)
                msg.setWindowTitle('Success')
                msg.setText('Bill created successfully!')
                msg.exec_()
            except Exception as e:
                msg = QMessageBox(self)
                msg.setIcon(QMessageBox.Critical)
                msg.setWindowTitle('Error')
                msg.setText(f'Failed to create bill: {str(e)}')
                msg.exec_()

    def edit_bill(self):
        current_row = self.table.currentRow()
        if current_row < 0:
            msg = QMessageBox(self)
            msg.setIcon(QMessageBox.Warning)
            msg.setWindowTitle('Warning')
            msg.setText('Please select a bill to edit.')
            msg.exec_()
            return

        bill_id = int(self.table.item(current_row, 0).text())
        bill_data = self.db.get_bill(bill_id)
        
        dialog = BillDialog(self, bill_data)
        if dialog.exec_() == QDialog.Accepted:
            data = dialog.get_bill_data()
            try:
                self.db.update_bill(bill_id, data['amount'], data['status'])
                self.load_bills()
                msg = QMessageBox(self)
                msg.setIcon(QMessageBox.Information)
                msg.setWindowTitle('Success')
                msg.setText('Bill updated successfully!')
                msg.exec_()
            except Exception as e:
                msg = QMessageBox(self)
                msg.setIcon(QMessageBox.Critical)
                msg.setWindowTitle('Error')
                msg.setText(f'Failed to update bill: {str(e)}')
                msg.exec_()

    def delete_bill(self):
        current_row = self.table.currentRow()
        if current_row < 0:
            msg = QMessageBox(self)
            msg.setIcon(QMessageBox.Warning)
            msg.setWindowTitle('Warning')
            msg.setText('Please select a bill to delete.')
            msg.exec_()
            return

        bill_id = int(self.table.item(current_row, 0).text())
        invoice_no = self.table.item(current_row, 4).text()

        msg = QMessageBox(self)
        msg.setIcon(QMessageBox.Question)
        msg.setWindowTitle('Confirm Delete')
        msg.setText(f'Are you sure you want to delete bill {invoice_no}?')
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
                self.db.delete_bill(bill_id)
                self.load_bills()
                msg = QMessageBox(self)
                msg.setIcon(QMessageBox.Information)
                msg.setWindowTitle('Success')
                msg.setText('Bill deleted successfully!')
                msg.exec_()
            except Exception as e:
                msg = QMessageBox(self)
                msg.setIcon(QMessageBox.Critical)
                msg.setWindowTitle('Error')
                msg.setText(f'Failed to delete bill: {str(e)}')
                msg.exec_()

    def search_bills(self):
        query = self.search_input.text()
        if query:
            bills = self.db.search_bills(query)
        else:
            bills = self.db.get_all_bills()

        self.table.setRowCount(len(bills))
        for i, bill in enumerate(bills):
            for j, value in enumerate(bill):
                if j == 2:  # Amount column
                    value = f'$ {value:.2f}'
                elif j == 5:  # Date column
                    value = datetime.strptime(value, '%Y-%m-%d %H:%M:%S').strftime('%Y-%m-%d %H:%M')
                item = QTableWidgetItem(str(value))
                item.setFlags(item.flags() & ~Qt.ItemIsEditable)
                self.table.setItem(i, j, item) 