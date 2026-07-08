from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QPushButton, QStackedWidget, QLabel)
from PyQt5.QtCore import Qt, QPropertyAnimation, QEasingCurve
from PyQt5.QtGui import QFont, QIcon
from .patient_window import PatientWindow
from .doctor_window import DoctorWindow
from .appointment_window import AppointmentWindow
from .billing_window import BillingWindow
from .staff_window import StaffWindow
from .room_window import RoomWindow
from .dashboard_window import DashboardWindow

class MainWindow(QMainWindow):
    def __init__(self, db, user_role):
        super().__init__()
        self.db = db
        self.user_role = user_role
        self.nav_buttons = {}  # Store navigation buttons
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle('Hospital Management System')
        self.setGeometry(100, 100, 1600, 900)  # Increased size to match screenshot
        self.setMinimumSize(1400, 800)  # Set minimum size to ensure good layout
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f0f0f0;
            }
            QPushButton {
                padding: 15px;
                text-align: left;
                background-color: #2196F3;
                color: white;
                border: none;
                border-radius: 8px;
                font-size: 18px;
                margin: 5px;
            }
            QPushButton:hover {
                background-color: #1976D2;
            }
            QPushButton:checked {
                background-color: #1565C0;
            }
            QLabel {
                color: #333;
                font-size: 18px;
            }
        """)

        # Create central widget and main layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        main_layout.setSpacing(0)
        main_layout.setContentsMargins(0, 0, 0, 0)

        # Create sidebar
        sidebar = QWidget()
        sidebar.setFixedWidth(250)
        sidebar.setStyleSheet("""
            QWidget {
                background-color: #2c3e50;
                color: white;
            }
        """)
        sidebar_layout = QVBoxLayout()
        sidebar_layout.setSpacing(10)
        sidebar_layout.setContentsMargins(0, 20, 0, 20)
        sidebar.setLayout(sidebar_layout)

        # Add title to sidebar
        title = QLabel('HMS')
        title.setFont(QFont('Arial', 24, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet('color: white; padding: 20px;')
        sidebar_layout.addWidget(title)

        # Create stacked widget for content
        self.content = QStackedWidget()
        self.content.setStyleSheet("""
            QStackedWidget {
                background-color: white;
                border-radius: 15px 0px 0px 15px;
            }
        """)

        # Create pages
        self.pages = {
            'dashboard': DashboardWindow(self.db),  # Replace placeholder with DashboardWindow
            'patients': PatientWindow(self.db),
            'doctors': DoctorWindow(self.db),
            'appointments': AppointmentWindow(self.db),
            'bills': BillingWindow(self.db),
            'staff': StaffWindow(self.db),
            'rooms': RoomWindow(self.db)
        }

        # Add pages to stacked widget
        for page in self.pages.values():
            self.content.addWidget(page)

        # Create navigation buttons
        nav_items = [
            ('Dashboard', 'dashboard'),
            ('Patients', 'patients'),
            ('Doctors', 'doctors'),
            ('Appointments', 'appointments'),
            ('Bills', 'bills'),
            ('Staff', 'staff'),
            ('Rooms', 'rooms')
        ]

        for button_text, page_name in nav_items:
            button = QPushButton(button_text)
            button.setObjectName(page_name)
            button.clicked.connect(lambda checked, name=page_name: self.change_page(name))
            button.setStyleSheet("""
                QPushButton {
                    padding: 12px;
                    text-align: left;
                    border: none;
                    border-radius: 4px;
                    margin: 2px 10px;
                    color: white;
                    font-size: 16px;
                    background-color: transparent;
                }
                QPushButton:hover {
                    background-color: rgba(255, 255, 255, 0.1);
                }
                QPushButton:checked {
                    background-color: rgba(255, 255, 255, 0.2);
                }
            """)
            button.setCheckable(True)
            self.nav_buttons[page_name] = button
            sidebar_layout.addWidget(button)
            if page_name == 'dashboard':
                button.setChecked(True)

        # Add stretch to push logout to bottom
        sidebar_layout.addStretch()

        # Add logout button
        logout_btn = QPushButton('Logout')
        logout_btn.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 12px;
                margin: 10px;
                font-size: 16px;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
        """)
        logout_btn.clicked.connect(self.logout)
        sidebar_layout.addWidget(logout_btn)

        # Add widgets to main layout
        main_layout.addWidget(sidebar)
        main_layout.addWidget(self.content)

        # Set initial page
        self.change_page('dashboard')

    def change_page(self, page_key):
        # Uncheck all buttons
        for btn in self.nav_buttons.values():
            btn.setChecked(False)
        
        # Check the clicked button
        if page_key in self.nav_buttons:
            self.nav_buttons[page_key].setChecked(True)
        
        # Change the page
        if page_key in self.pages:
            self.content.setCurrentWidget(self.pages[page_key])
            # Refresh dashboard if switching to it
            if page_key == 'dashboard':
                self.pages['dashboard'].refresh()

    def logout(self):
        self.close()