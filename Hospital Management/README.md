# Hospital Management System

A modern hospital management system built with Python, PyQt5, and SQLite3.

## Features

- User authentication (Admin/Staff login)
- Patient management
- Doctor management
- Appointment scheduling
- Billing and invoicing
- Staff management
- Room management
- Modern and clean UI with sidebar navigation

## Requirements

- Python 3.10 only
- PyQt5
- SQLite3 (included with Python)

## Installation

1. Clone this repository:
```bash
git clone <repository-url>
cd hospital-management
```

2. Create a virtual environment (recommended):
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install required packages:
```bash
pip install -r requirements.txt
```

## Running the Application

1. Activate your virtual environment if not already activated:
```bash
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Run the main application:
```bash
python main.py
```

## Default Login Credentials

- Username: admin
- Password: admin123

## Project Structure

```
hospital-management/
├── main.py              # Application entry point
├── database.py          # Database operations
├── requirements.txt     # Project dependencies
├── README.md           # This file
└── ui/                 # UI components
    ├── login_window.py
    └── main_window.py
```

## Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details. 