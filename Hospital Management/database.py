import sqlite3
from datetime import datetime

class Database:
    def __init__(self):
        self.conn = sqlite3.connect('hospital.db')
        self.cursor = self.conn.cursor()
        self.create_tables()
    
    def execute_query(self, query, parameters=()):
        """Execute a query with optional parameters."""
        try:
            self.cursor.execute(query, parameters)
            self.conn.commit()
        except sqlite3.Error as e:
            print(f"Database error: {e}")
            raise

    def execute_read_query(self, query, parameters=()):
        """Execute a read query with optional parameters."""
        try:
            self.cursor.execute(query, parameters)
            return self.cursor.fetchall()
        except sqlite3.Error as e:
            print(f"Database error: {e}")
            raise

    def create_tables(self):
        """Create all necessary tables in the database."""
        # Create doctors table
        doctors_table = """
            CREATE TABLE IF NOT EXISTS doctors (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                specialization TEXT NOT NULL,
                contact TEXT NOT NULL,
                email TEXT,
                schedule TEXT,
                status TEXT DEFAULT 'Active',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """
        self.execute_query(doctors_table)

        # Create patients table
        patients_table = """
            CREATE TABLE IF NOT EXISTS patients (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                age INTEGER NOT NULL,
                gender TEXT NOT NULL,
                contact TEXT NOT NULL,
                medical_history TEXT,
                address TEXT,
                status TEXT DEFAULT 'Active',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """
        self.execute_query(patients_table)

        # Create appointments table
        appointments_table = """
            CREATE TABLE IF NOT EXISTS appointments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id INTEGER NOT NULL,
                doctor_id INTEGER NOT NULL,
                date DATE NOT NULL,
                time TIME NOT NULL,
                status TEXT DEFAULT 'Scheduled',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (patient_id) REFERENCES patients (id),
                FOREIGN KEY (doctor_id) REFERENCES doctors (id)
            )
        """
        self.execute_query(appointments_table)

        # Create bills table
        bills_table = """
            CREATE TABLE IF NOT EXISTS bills (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id INTEGER NOT NULL,
                amount DECIMAL(10, 2) NOT NULL,
                status TEXT DEFAULT 'Pending',
                invoice_no TEXT UNIQUE NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (patient_id) REFERENCES patients (id)
            )
        """
        self.execute_query(bills_table)

        # Create staff table
        staff_table = """
            CREATE TABLE IF NOT EXISTS staff (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                role TEXT NOT NULL,
                department TEXT NOT NULL,
                contact TEXT,
                email TEXT,
                join_date DATE NOT NULL,
                salary DECIMAL(10, 2) NOT NULL,
                status TEXT DEFAULT 'Active',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """
        self.execute_query(staff_table)

        # Create rooms table (placeholder for future implementation)
        rooms_table = """
            CREATE TABLE IF NOT EXISTS rooms (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                room_number TEXT UNIQUE NOT NULL,
                type TEXT NOT NULL,
                status TEXT DEFAULT 'Available',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """
        self.execute_query(rooms_table)

        # Create users table for authentication
        users_table = """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """
        self.execute_query(users_table)

        # Insert default admin user if not exists
        insert_admin = """
            INSERT OR IGNORE INTO users (username, password, role)
            VALUES ('admin', 'admin123', 'admin')
        """
        self.execute_query(insert_admin)

    def close(self):
        self.conn.close()

    def verify_login(self, username, password):
        result = self.execute_read_query(
            'SELECT role FROM users WHERE username = ? AND password = ?',
            (username, password)
        )
        return result[0][0] if result else None

    def add_patient(self, name, age, gender, contact, medical_history=None, address=None):
        query = '''
            INSERT INTO patients (name, age, gender, contact, medical_history, address)
            VALUES (?, ?, ?, ?, ?, ?)
        '''
        self.execute_query(query, (name, age, gender, contact, medical_history, address))
        return self.cursor.lastrowid

    def get_all_patients(self):
        query = '''
            SELECT id, name, age, gender, contact, medical_history, address, status
            FROM patients
            ORDER BY created_at DESC
        '''
        return self.execute_read_query(query)

    def get_patient(self, patient_id):
        query = '''
            SELECT id, name, age, gender, contact, medical_history, address, status
            FROM patients
            WHERE id = ?
        '''
        result = self.execute_read_query(query, (patient_id,))
        return result[0] if result else None

    def update_patient(self, patient_id, name, age, gender, contact, medical_history=None, address=None):
        query = '''
            UPDATE patients
            SET name = ?, age = ?, gender = ?, contact = ?, medical_history = ?, address = ?
            WHERE id = ?
        '''
        self.execute_query(query, (name, age, gender, contact, medical_history, address, patient_id))

    def delete_patient(self, patient_id):
        self.execute_query('DELETE FROM patients WHERE id = ?', (patient_id,))

    def search_patients(self, query_text):
        query = '''
            SELECT id, name, age, gender, contact, medical_history, address, status
            FROM patients
            WHERE name LIKE ? OR contact LIKE ? OR medical_history LIKE ?
            ORDER BY created_at DESC
        '''
        search_pattern = f'%{query_text}%'
        return self.execute_read_query(query, (search_pattern, search_pattern, search_pattern))

    def add_doctor(self, name, specialty, contact, schedule=None):
        query = '''
            INSERT INTO doctors (name, specialization, contact, schedule)
            VALUES (?, ?, ?, ?)
        '''
        self.execute_query(query, (name, specialty, contact, schedule))
        return self.cursor.lastrowid

    def get_all_doctors(self):
        query = '''
            SELECT id, name, specialization, contact, schedule, status
            FROM doctors
            ORDER BY created_at DESC
        '''
        return self.execute_read_query(query)

    def get_doctor(self, doctor_id):
        query = '''
            SELECT id, name, specialization, contact, schedule, status
            FROM doctors
            WHERE id = ?
        '''
        result = self.execute_read_query(query, (doctor_id,))
        return result[0] if result else None

    def update_doctor(self, doctor_id, name, specialty, contact, schedule=None):
        query = '''
            UPDATE doctors
            SET name = ?, specialization = ?, contact = ?, schedule = ?
            WHERE id = ?
        '''
        self.execute_query(query, (name, specialty, contact, schedule, doctor_id))

    def delete_doctor(self, doctor_id):
        self.execute_query('DELETE FROM doctors WHERE id = ?', (doctor_id,))

    def search_doctors(self, query_text):
        query = '''
            SELECT id, name, specialization, contact, schedule, status
            FROM doctors
            WHERE name LIKE ? OR specialization LIKE ? OR contact LIKE ?
            ORDER BY created_at DESC
        '''
        search_pattern = f'%{query_text}%'
        return self.execute_read_query(query, (search_pattern, search_pattern, search_pattern))

    def add_appointment(self, patient_id, doctor_id, date, time, status='Scheduled'):
        query = '''
            INSERT INTO appointments (patient_id, doctor_id, date, time, status)
            VALUES (?, ?, ?, ?, ?)
        '''
        self.execute_query(query, (patient_id, doctor_id, date, time, status))
        return self.cursor.lastrowid

    def get_all_appointments(self):
        query = '''
            SELECT a.id, p.name as patient_name, d.name as doctor_name,
                   a.date, a.time, a.status
            FROM appointments a
            JOIN patients p ON a.patient_id = p.id
            JOIN doctors d ON a.doctor_id = d.id
            ORDER BY a.date DESC, a.time DESC
        '''
        return self.execute_read_query(query)

    def get_appointment(self, appointment_id):
        query = '''
            SELECT a.id, a.patient_id, a.doctor_id, a.date, a.time, a.status
            FROM appointments a
            WHERE a.id = ?
        '''
        result = self.execute_read_query(query, (appointment_id,))
        return result[0] if result else None

    def update_appointment(self, appointment_id, patient_id, doctor_id, date, time, status=None):
        query = '''
            UPDATE appointments
            SET patient_id = ?, doctor_id = ?, date = ?, time = ?, status = ?
            WHERE id = ?
        '''
        self.execute_query(query, (patient_id, doctor_id, date, time, status, appointment_id))

    def delete_appointment(self, appointment_id):
        self.execute_query('DELETE FROM appointments WHERE id = ?', (appointment_id,))

    def search_appointments(self, query_text):
        query = '''
            SELECT a.id, p.name as patient_name, d.name as doctor_name,
                   a.date, a.time, a.status
            FROM appointments a
            JOIN patients p ON a.patient_id = p.id
            JOIN doctors d ON a.doctor_id = d.id
            WHERE p.name LIKE ? OR d.name LIKE ? OR a.date LIKE ?
            ORDER BY a.date DESC, a.time DESC
        '''
        search_pattern = f'%{query_text}%'
        return self.execute_read_query(query, (search_pattern, search_pattern, search_pattern))

    def get_available_doctors(self):
        query = '''
            SELECT id, name, specialization
            FROM doctors
            WHERE status = 'Active'
            ORDER BY name
        '''
        return self.execute_read_query(query)

    def get_active_patients(self):
        query = '''
            SELECT id, name, contact
            FROM patients
            WHERE status = 'Active'
            ORDER BY name
        '''
        return self.execute_read_query(query)

    def add_bill(self, patient_id, amount, invoice_no):
        query = '''
            INSERT INTO bills (patient_id, amount, invoice_no)
            VALUES (?, ?, ?)
        '''
        self.execute_query(query, (patient_id, amount, invoice_no))
        return self.cursor.lastrowid

    def get_all_bills(self):
        query = '''
            SELECT b.id, p.name as patient_name, b.amount, b.status,
                   b.invoice_no, b.created_at
            FROM bills b
            JOIN patients p ON b.patient_id = p.id
            ORDER BY b.created_at DESC
        '''
        return self.execute_read_query(query)

    def get_bill(self, bill_id):
        query = '''
            SELECT b.id, b.patient_id, b.amount, b.status,
                   b.invoice_no, b.created_at
            FROM bills b
            WHERE b.id = ?
        '''
        result = self.execute_read_query(query, (bill_id,))
        return result[0] if result else None

    def update_bill(self, bill_id, amount, status):
        query = '''
            UPDATE bills
            SET amount = ?, status = ?
            WHERE id = ?
        '''
        self.execute_query(query, (amount, status, bill_id))

    def delete_bill(self, bill_id):
        self.execute_query('DELETE FROM bills WHERE id = ?', (bill_id,))

    def search_bills(self, query_text):
        query = '''
            SELECT b.id, p.name as patient_name, b.amount, b.status,
                   b.invoice_no, b.created_at
            FROM bills b
            JOIN patients p ON b.patient_id = p.id
            WHERE p.name LIKE ? OR b.invoice_no LIKE ? OR b.status LIKE ?
            ORDER BY b.created_at DESC
        '''
        search_pattern = f'%{query_text}%'
        return self.execute_read_query(query, (search_pattern, search_pattern, search_pattern))

    def get_patient_bills(self, patient_id):
        query = '''
            SELECT id, amount, status, invoice_no, created_at
            FROM bills
            WHERE patient_id = ?
            ORDER BY created_at DESC
        '''
        return self.execute_read_query(query, (patient_id,))

    def generate_invoice_number(self):
        timestamp = datetime.now().strftime('%Y%m%d%H%M')
        result = self.execute_read_query('SELECT COUNT(*) FROM bills')
        count = result[0][0] + 1
        return f'INV-{timestamp}-{count:04d}'

    def add_staff(self, name, role, department, contact, email, join_date, salary, status):
        """Add a new staff member to the database."""
        query = """
            INSERT INTO staff (name, role, department, contact, email, join_date, salary, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """
        self.execute_query(query, (name, role, department, contact, email, join_date, salary, status))
        return self.cursor.lastrowid

    def get_all_staff(self):
        """Get all staff members from the database."""
        query = """
            SELECT id, name, role, department, contact, email, join_date, salary, status
            FROM staff
            ORDER BY name
        """
        return self.execute_read_query(query)

    def get_staff(self, staff_id):
        """Get a specific staff member by ID."""
        query = """
            SELECT id, name, role, department, contact, email, join_date, salary, status
            FROM staff
            WHERE id = ?
        """
        result = self.execute_read_query(query, (staff_id,))
        return result[0] if result else None

    def update_staff(self, staff_id, name, role, department, contact, email, join_date, salary, status):
        """Update a staff member's information."""
        query = """
            UPDATE staff
            SET name = ?, role = ?, department = ?, contact = ?, email = ?, 
                join_date = ?, salary = ?, status = ?
            WHERE id = ?
        """
        self.execute_query(query, (name, role, department, contact, email, join_date, salary, status, staff_id))

    def delete_staff(self, staff_id):
        """Delete a staff member from the database."""
        query = "DELETE FROM staff WHERE id = ?"
        self.execute_query(query, (staff_id,))

    def search_staff(self, search_term):
        """Search for staff members by name, role, department, or status."""
        query = """
            SELECT id, name, role, department, contact, email, join_date, salary, status
            FROM staff
            WHERE name LIKE ? OR role LIKE ? OR department LIKE ? OR status LIKE ?
            ORDER BY name
        """
        search_pattern = f"%{search_term}%"
        return self.execute_read_query(query, (search_pattern, search_pattern, search_pattern, search_pattern))

    def add_room(self, room_number, room_type, status='Available'):
        """Add a new room to the database."""
        query = """
            INSERT INTO rooms (room_number, type, status)
            VALUES (?, ?, ?)
        """
        self.execute_query(query, (room_number, room_type, status))
        return self.cursor.lastrowid

    def get_all_rooms(self):
        """Get all rooms from the database."""
        query = """
            SELECT id, room_number, type, status
            FROM rooms
            ORDER BY room_number
        """
        return self.execute_read_query(query)

    def get_room(self, room_id):
        """Get a specific room by ID."""
        query = """
            SELECT id, room_number, type, status
            FROM rooms
            WHERE id = ?
        """
        result = self.execute_read_query(query, (room_id,))
        return result[0] if result else None

    def update_room(self, room_id, room_number, room_type, status):
        """Update a room's information."""
        query = """
            UPDATE rooms
            SET room_number = ?, type = ?, status = ?
            WHERE id = ?
        """
        self.execute_query(query, (room_number, room_type, status, room_id))

    def delete_room(self, room_id):
        """Delete a room from the database."""
        query = "DELETE FROM rooms WHERE id = ?"
        self.execute_query(query, (room_id,))

    def search_rooms(self, search_term):
        """Search for rooms by room number, type, or status."""
        query = """
            SELECT id, room_number, type, status
            FROM rooms
            WHERE room_number LIKE ? OR type LIKE ? OR status LIKE ?
            ORDER BY room_number
        """
        search_pattern = f"%{search_term}%"
        return self.execute_read_query(query, (search_pattern, search_pattern, search_pattern))

    def get_available_rooms(self):
        """Get all available rooms."""
        query = """
            SELECT id, room_number, type
            FROM rooms
            WHERE status = 'Available'
            ORDER BY room_number
        """
        return self.execute_read_query(query)

    def get_dashboard_stats(self):
        """Get statistics for dashboard"""
        try:
            stats = {}
            
            # Total patients
            result = self.cursor.execute("SELECT COUNT(*) FROM patients").fetchone()
            stats['total_patients'] = result[0] if result else 0
            
            # Total doctors
            result = self.cursor.execute("SELECT COUNT(*) FROM doctors").fetchone()
            stats['total_doctors'] = result[0] if result else 0
            
            # Total staff
            result = self.cursor.execute("SELECT COUNT(*) FROM staff").fetchone()
            stats['total_staff'] = result[0] if result else 0
            
            # Today's appointments
            today = datetime.now().strftime('%Y-%m-%d')
            result = self.cursor.execute(
                "SELECT COUNT(*) FROM appointments WHERE date = ?", 
                (today,)
            ).fetchone()
            stats['today_appointments'] = result[0] if result else 0
            
            # Available rooms
            result = self.cursor.execute(
                "SELECT COUNT(*) FROM rooms WHERE status = 'Available'"
            ).fetchone()
            stats['available_rooms'] = result[0] if result else 0
            
            # Pending bills
            result = self.cursor.execute(
                "SELECT COUNT(*) FROM bills WHERE status = 'Pending'"
            ).fetchone()
            stats['pending_bills'] = result[0] if result else 0
            
            return stats
            
        except Exception as e:
            print(f"Error getting dashboard stats: {str(e)}")
            return {
                'total_patients': 0,
                'total_doctors': 0,
                'total_staff': 0,
                'today_appointments': 0,
                'available_rooms': 0,
                'pending_bills': 0
            }

    def get_recent_activities(self):
        """Get recent activities for dashboard"""
        try:
            # Get recent appointments
            appointments = self.cursor.execute("""
                SELECT 
                    a.date || ' ' || a.time as time,
                    'Appointment' as activity,
                    p.name || ' with Dr. ' || d.name as details
                FROM appointments a
                JOIN patients p ON a.patient_id = p.id
                JOIN doctors d ON a.doctor_id = d.id
                ORDER BY a.date DESC, a.time DESC
                LIMIT 5
            """).fetchall()

            # Get recent bills
            bills = self.cursor.execute("""
                SELECT 
                    b.created_at as time,
                    'Bill' as activity,
                    p.name || ' - $' || b.amount as details
                FROM bills b
                JOIN patients p ON b.patient_id = p.id
                ORDER BY b.created_at DESC
                LIMIT 5
            """).fetchall()

            # Combine and sort activities
            activities = []
            for row in appointments:
                activities.append({
                    'time': row[0],
                    'activity': row[1],
                    'details': row[2]
                })
            for row in bills:
                activities.append({
                    'time': row[0],
                    'activity': row[1],
                    'details': row[2]
                })

            # Sort by time and take the 5 most recent
            activities.sort(key=lambda x: x['time'], reverse=True)
            return activities[:5]

        except Exception as e:
            print(f"Error getting recent activities: {str(e)}")
            return []

    def get_upcoming_appointments(self):
        """Get upcoming appointments for the dashboard"""
        try:
            today = datetime.now().strftime('%Y-%m-%d')
            upcoming = self.execute_read_query("""
                SELECT 
                    a.date || ' ' || a.time as time,
                    p.name as patient,
                    d.name as doctor,
                    a.status
                FROM appointments a
                JOIN patients p ON a.patient_id = p.id
                JOIN doctors d ON a.doctor_id = d.id
                WHERE a.date >= ?
                ORDER BY a.date ASC, a.time ASC
                LIMIT 5
            """, (today,))
            
            return [{
                'time': app[0],
                'patient': app[1],
                'doctor': app[2],
                'status': app[3]
            } for app in upcoming]
            
        except Exception as e:
            print(f"Error getting upcoming appointments: {str(e)}")
            return [] 