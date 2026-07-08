import sys
from PyQt5.QtWidgets import QApplication
from database import Database
from ui.login_window import LoginWindow
from ui.main_window import MainWindow

class HospitalManagementSystem:
    def __init__(self):
        self.app = QApplication(sys.argv)
        self.db = Database()
        self.login_window = None
        self.main_window = None

    def start(self):
        self.show_login()
        return self.app.exec_()

    def show_login(self):
        self.login_window = LoginWindow(self.db, self.on_login_success)
        self.login_window.show()

    def on_login_success(self, role):
        self.login_window.close()
        self.main_window = MainWindow(self.db, role)
        self.main_window.show()

if __name__ == '__main__':
    hms = HospitalManagementSystem()
    sys.exit(hms.start()) 