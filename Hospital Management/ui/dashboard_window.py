from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QPushButton, QFrame, QGridLayout, QTableWidget,
                             QTableWidgetItem, QHeaderView)
from PyQt5.QtCore import Qt, QTimer, QDateTime
from PyQt5.QtGui import QFont, QIcon
from datetime import datetime, timedelta

class StatisticCard(QFrame):
    def __init__(self, title, icon_text, parent=None):
        super().__init__(parent)
        self.init_ui(title, icon_text)

    def init_ui(self, title, icon_text):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(10)

        # Icon and count in horizontal layout
        top_layout = QHBoxLayout()
        
        # Icon
        icon = QLabel(icon_text)
        icon.setStyleSheet("""
            QLabel {
                font-size: 24px;
                color: #2c3e50;
            }
        """)
        top_layout.addWidget(icon)
        
        # Count
        self.count_label = QLabel("0")
        self.count_label.setStyleSheet("""
            QLabel {
                font-size: 28px;
                font-weight: bold;
                color: #2c3e50;
            }
        """)
        self.count_label.setAlignment(Qt.AlignRight)
        top_layout.addWidget(self.count_label)
        
        layout.addLayout(top_layout)
        
        # Title
        title_label = QLabel(title)
        title_label.setStyleSheet("""
            QLabel {
                color: #7f8c8d;
                font-size: 14px;
            }
        """)
        layout.addWidget(title_label)

        self.setStyleSheet("""
            StatisticCard {
                background-color: white;
                border-radius: 10px;
                border: 1px solid #e0e0e0;
            }
            StatisticCard:hover {
                border: 1px solid #3498db;
            }
        """)

    def update_count(self, count):
        self.count_label.setText(str(count))

class DashboardWindow(QWidget):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.init_ui()
        
        # Update dashboard every 1 minute
        self.timer = QTimer()
        self.timer.timeout.connect(self.refresh)
        self.timer.start(60000)  # 60000 ms = 1 minute
        
        # Initial update
        self.refresh()

    def init_ui(self):
        main_layout = QVBoxLayout()
        main_layout.setSpacing(20)
        main_layout.setContentsMargins(20, 20, 20, 20)

        # Header Frame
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
        
        title = QLabel("Dashboard")
        title.setStyleSheet("""
            QLabel {
                color: white;
                font-size: 24px;
                font-weight: bold;
            }
        """)
        title.setAlignment(Qt.AlignCenter)
        header_layout.addWidget(title)
        
        self.last_updated = QLabel()
        self.last_updated.setStyleSheet("""
            QLabel {
                color: white;
                font-size: 14px;
            }
        """)
        self.last_updated.setAlignment(Qt.AlignCenter)
        header_layout.addWidget(self.last_updated)
        
        header_frame.setLayout(header_layout)
        main_layout.addWidget(header_frame)

        # Statistics Cards (2 rows of 3 cards)
        stats_layout = QVBoxLayout()
        
        # First row
        row1_layout = QHBoxLayout()
        self.patients_card = StatisticCard("Total Patients", "👥")
        self.doctors_card = StatisticCard("Total Doctors", "👨‍⚕️")
        self.staff_card = StatisticCard("Total Staff", "👨‍💼")
        
        row1_layout.addWidget(self.patients_card)
        row1_layout.addWidget(self.doctors_card)
        row1_layout.addWidget(self.staff_card)
        stats_layout.addLayout(row1_layout)
        
        # Second row
        row2_layout = QHBoxLayout()
        self.appointments_card = StatisticCard("Today's Appointments", "📅")
        self.rooms_card = StatisticCard("Available Rooms", "🏥")
        self.bills_card = StatisticCard("Pending Bills", "💰")
        
        row2_layout.addWidget(self.appointments_card)
        row2_layout.addWidget(self.rooms_card)
        row2_layout.addWidget(self.bills_card)
        stats_layout.addLayout(row2_layout)
        
        main_layout.addLayout(stats_layout)

        # Recent Activity and Upcoming Appointments in horizontal layout
        tables_layout = QHBoxLayout()
        
        # Recent Activity
        activity_frame = QFrame()
        activity_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 10px;
                border: 1px solid #e0e0e0;
            }
        """)
        activity_layout = QVBoxLayout(activity_frame)
        
        activity_title = QLabel("Recent Activity")
        activity_title.setStyleSheet("""
            QLabel {
                color: #2c3e50;
                font-size: 18px;
                font-weight: bold;
                padding: 10px 0;
            }
        """)
        activity_layout.addWidget(activity_title)
        
        self.activity_table = QTableWidget()
        self.activity_table.setColumnCount(3)
        self.activity_table.setHorizontalHeaderLabels(["Time", "Type", "Details"])
        self.activity_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.activity_table.setStyleSheet("""
            QTableWidget {
                border: none;
                background-color: white;
            }
            QHeaderView::section {
                background-color: #f8f9fa;
                padding: 8px;
                border: none;
                border-bottom: 2px solid #e0e0e0;
                font-weight: bold;
                color: #2c3e50;
            }
            QTableWidget::item {
                padding: 8px;
                border-bottom: 1px solid #f0f0f0;
            }
        """)
        self.activity_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.activity_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.activity_table.verticalHeader().setVisible(False)
        activity_layout.addWidget(self.activity_table)
        
        tables_layout.addWidget(activity_frame)
        
        # Upcoming Appointments
        appointments_frame = QFrame()
        appointments_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 10px;
                border: 1px solid #e0e0e0;
            }
        """)
        appointments_layout = QVBoxLayout(appointments_frame)
        
        appointments_title = QLabel("Upcoming Appointments")
        appointments_title.setStyleSheet("""
            QLabel {
                color: #2c3e50;
                font-size: 18px;
                font-weight: bold;
                padding: 10px 0;
            }
        """)
        appointments_layout.addWidget(appointments_title)
        
        self.appointments_table = QTableWidget()
        self.appointments_table.setColumnCount(4)
        self.appointments_table.setHorizontalHeaderLabels(["Time", "Patient", "Doctor", "Status"])
        self.appointments_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.appointments_table.setStyleSheet("""
            QTableWidget {
                border: none;
                background-color: white;
            }
            QHeaderView::section {
                background-color: #f8f9fa;
                padding: 8px;
                border: none;
                border-bottom: 2px solid #e0e0e0;
                font-weight: bold;
                color: #2c3e50;
            }
            QTableWidget::item {
                padding: 8px;
                border-bottom: 1px solid #f0f0f0;
            }
        """)
        self.appointments_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.appointments_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.appointments_table.verticalHeader().setVisible(False)
        appointments_layout.addWidget(self.appointments_table)
        
        tables_layout.addWidget(appointments_frame)
        
        main_layout.addLayout(tables_layout)
        
        self.setLayout(main_layout)
        self.setStyleSheet("""
            QWidget {
                background-color: #f5f6fa;
            }
        """)

    def refresh(self):
        """Update all dashboard components with latest data"""
        try:
            # Update statistics
            stats = self.db.get_dashboard_stats()
            self.patients_card.update_count(stats['total_patients'])
            self.doctors_card.update_count(stats['total_doctors'])
            self.staff_card.update_count(stats['total_staff'])
            self.appointments_card.update_count(stats['today_appointments'])
            self.rooms_card.update_count(stats['available_rooms'])
            self.bills_card.update_count(stats['pending_bills'])
            
            # Update recent activity
            activities = self.db.get_recent_activities()
            self.activity_table.setRowCount(len(activities))
            for row, activity in enumerate(activities):
                self.activity_table.setItem(row, 0, QTableWidgetItem(activity['time']))
                self.activity_table.setItem(row, 1, QTableWidgetItem(activity['activity']))
                self.activity_table.setItem(row, 2, QTableWidgetItem(activity['details']))
            
            # Update upcoming appointments
            appointments = self.db.get_upcoming_appointments()
            self.appointments_table.setRowCount(len(appointments))
            for row, appointment in enumerate(appointments):
                self.appointments_table.setItem(row, 0, QTableWidgetItem(appointment['time']))
                self.appointments_table.setItem(row, 1, QTableWidgetItem(appointment['patient']))
                self.appointments_table.setItem(row, 2, QTableWidgetItem(appointment['doctor']))
                self.appointments_table.setItem(row, 3, QTableWidgetItem(appointment['status']))
            
            # Update last updated time
            current_time = QDateTime.currentDateTime().toString('yyyy-MM-dd HH:mm:ss')
            self.last_updated.setText(f"Last Updated: {current_time}")
            
        except Exception as e:
            print(f"Error updating dashboard: {str(e)}") 