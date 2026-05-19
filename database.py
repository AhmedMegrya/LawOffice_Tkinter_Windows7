import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "law_office.db")

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    c = conn.cursor()

    c.execute("""CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        full_name TEXT,
        role TEXT DEFAULT 'user',
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )""")

    c.execute("""CREATE TABLE IF NOT EXISTS clients (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        phone TEXT,
        whatsapp TEXT,
        national_id TEXT,
        address TEXT,
        email TEXT,
        client_type TEXT DEFAULT 'فرد',
        notes TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )""")

    c.execute("""CREATE TABLE IF NOT EXISTS cases (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        client_id INTEGER,
        case_type TEXT,
        case_number TEXT,
        case_year TEXT,
        court TEXT,
        circuit TEXT,
        opponent TEXT,
        subject TEXT,
        last_action TEXT,
        status TEXT DEFAULT 'جارية',
        notes TEXT,
        folder_path TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(client_id) REFERENCES clients(id)
    )""")

    c.execute("""CREATE TABLE IF NOT EXISTS sessions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        case_id INTEGER,
        session_date TEXT,
        court TEXT,
        previous_decision TEXT,
        next_required TEXT,
        result TEXT,
        status TEXT DEFAULT 'قادمة',
        notes TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(case_id) REFERENCES cases(id)
    )""")

    c.execute("""CREATE TABLE IF NOT EXISTS fees (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        client_id INTEGER,
        case_id INTEGER,
        total_fees REAL DEFAULT 0,
        paid REAL DEFAULT 0,
        remaining REAL DEFAULT 0,
        payment_date TEXT,
        payment_method TEXT DEFAULT 'نقدي',
        notes TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(client_id) REFERENCES clients(id),
        FOREIGN KEY(case_id) REFERENCES cases(id)
    )""")

    c.execute("""CREATE TABLE IF NOT EXISTS expenses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        case_id INTEGER,
        expense_type TEXT,
        amount REAL DEFAULT 0,
        expense_date TEXT,
        description TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(case_id) REFERENCES cases(id)
    )""")

    c.execute("""CREATE TABLE IF NOT EXISTS powers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        power_number TEXT,
        power_year TEXT,
        notary_office TEXT,
        client_name TEXT,
        attorney_name TEXT,
        power_type TEXT,
        power_date TEXT,
        notes TEXT,
        file_path TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )""")

    c.execute("""CREATE TABLE IF NOT EXISTS archive_files (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        case_id INTEGER,
        file_name TEXT,
        file_path TEXT,
        category TEXT DEFAULT '09_Others',
        uploaded_at TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(case_id) REFERENCES cases(id)
    )""")

    c.execute("""CREATE TABLE IF NOT EXISTS settings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        key TEXT UNIQUE,
        value TEXT
    )""")

    # Default admin user
    c.execute("SELECT id FROM users WHERE username='admin'")
    if not c.fetchone():
        c.execute("INSERT INTO users (username, password, full_name, role) VALUES (?,?,?,?)",
                  ('admin', 'admin123', 'مدير النظام', 'admin'))

    # Default settings
    c.execute("INSERT OR IGNORE INTO settings (key, value) VALUES (?,?)",
              ('office_name', 'مكتب المستشار/ أحمد شعبان مجرية للمحاماة والاستشارات القانونية'))

    conn.commit()
    conn.close()

# ===== CLIENTS =====
def get_all_clients():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM clients ORDER BY name").fetchall()
    conn.close()
    return rows

def search_clients(query):
    conn = get_connection()
    rows = conn.execute("SELECT * FROM clients WHERE name LIKE ? OR phone LIKE ? OR national_id LIKE ?",
                        (f'%{query}%', f'%{query}%', f'%{query}%')).fetchall()
    conn.close()
    return rows

def add_client(data):
    conn = get_connection()
    conn.execute("""INSERT INTO clients (name,phone,whatsapp,national_id,address,email,client_type,notes)
                    VALUES (?,?,?,?,?,?,?,?)""", data)
    conn.commit()
    conn.close()

def update_client(client_id, data):
    conn = get_connection()
    conn.execute("""UPDATE clients SET name=?,phone=?,whatsapp=?,national_id=?,address=?,email=?,client_type=?,notes=?
                    WHERE id=?""", (*data, client_id))
    conn.commit()
    conn.close()

def delete_client(client_id):
    conn = get_connection()
    conn.execute("DELETE FROM clients WHERE id=?", (client_id,))
    conn.commit()
    conn.close()

# ===== CASES =====
def get_all_cases():
    conn = get_connection()
    rows = conn.execute("""SELECT cases.*, clients.name as client_name FROM cases
                           LEFT JOIN clients ON cases.client_id=clients.id ORDER BY cases.id DESC""").fetchall()
    conn.close()
    return rows

def search_cases(query):
    conn = get_connection()
    rows = conn.execute("""SELECT cases.*, clients.name as client_name FROM cases
                           LEFT JOIN clients ON cases.client_id=clients.id
                           WHERE cases.case_number LIKE ? OR cases.subject LIKE ? OR clients.name LIKE ?
                           OR cases.opponent LIKE ?""",
                        (f'%{query}%',)*4).fetchall()
    conn.close()
    return rows

def add_case(data):
    conn = get_connection()
    c = conn.cursor()
    c.execute("""INSERT INTO cases (client_id,case_type,case_number,case_year,court,circuit,opponent,subject,last_action,status,notes,folder_path)
                 VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""", data)
    case_id = c.lastrowid
    conn.commit()
    conn.close()
    return case_id

def update_case(case_id, data):
    conn = get_connection()
    conn.execute("""UPDATE cases SET client_id=?,case_type=?,case_number=?,case_year=?,court=?,circuit=?,
                    opponent=?,subject=?,last_action=?,status=?,notes=? WHERE id=?""", (*data, case_id))
    conn.commit()
    conn.close()

def delete_case(case_id):
    conn = get_connection()
    conn.execute("DELETE FROM cases WHERE id=?", (case_id,))
    conn.commit()
    conn.close()

# ===== SESSIONS =====
def get_all_sessions():
    conn = get_connection()
    rows = conn.execute("""SELECT sessions.*, cases.case_number, cases.subject, clients.name as client_name
                           FROM sessions LEFT JOIN cases ON sessions.case_id=cases.id
                           LEFT JOIN clients ON cases.client_id=clients.id
                           ORDER BY sessions.session_date DESC""").fetchall()
    conn.close()
    return rows

def get_today_sessions(today):
    conn = get_connection()
    rows = conn.execute("""SELECT sessions.*, cases.case_number, cases.subject, clients.name as client_name
                           FROM sessions LEFT JOIN cases ON sessions.case_id=cases.id
                           LEFT JOIN clients ON cases.client_id=clients.id
                           WHERE sessions.session_date=?""", (today,)).fetchall()
    conn.close()
    return rows

def get_upcoming_sessions(today):
    conn = get_connection()
    rows = conn.execute("""SELECT sessions.*, cases.case_number, cases.subject, clients.name as client_name
                           FROM sessions LEFT JOIN cases ON sessions.case_id=cases.id
                           LEFT JOIN clients ON cases.client_id=clients.id
                           WHERE sessions.session_date >= ? ORDER BY sessions.session_date""", (today,)).fetchall()
    conn.close()
    return rows

def add_session(data):
    conn = get_connection()
    conn.execute("""INSERT INTO sessions (case_id,session_date,court,previous_decision,next_required,result,status,notes)
                    VALUES (?,?,?,?,?,?,?,?)""", data)
    conn.commit()
    conn.close()

def update_session(session_id, data):
    conn = get_connection()
    conn.execute("""UPDATE sessions SET case_id=?,session_date=?,court=?,previous_decision=?,next_required=?,
                    result=?,status=?,notes=? WHERE id=?""", (*data, session_id))
    conn.commit()
    conn.close()

def delete_session(session_id):
    conn = get_connection()
    conn.execute("DELETE FROM sessions WHERE id=?", (session_id,))
    conn.commit()
    conn.close()

# ===== FEES =====
def get_all_fees():
    conn = get_connection()
    rows = conn.execute("""SELECT fees.*, clients.name as client_name, cases.case_number
                           FROM fees LEFT JOIN clients ON fees.client_id=clients.id
                           LEFT JOIN cases ON fees.case_id=cases.id
                           ORDER BY fees.id DESC""").fetchall()
    conn.close()
    return rows

def add_fee(data):
    conn = get_connection()
    conn.execute("""INSERT INTO fees (client_id,case_id,total_fees,paid,remaining,payment_date,payment_method,notes)
                    VALUES (?,?,?,?,?,?,?,?)""", data)
    conn.commit()
    conn.close()

def update_fee(fee_id, data):
    conn = get_connection()
    conn.execute("""UPDATE fees SET client_id=?,case_id=?,total_fees=?,paid=?,remaining=?,payment_date=?,
                    payment_method=?,notes=? WHERE id=?""", (*data, fee_id))
    conn.commit()
    conn.close()

def delete_fee(fee_id):
    conn = get_connection()
    conn.execute("DELETE FROM fees WHERE id=?", (fee_id,))
    conn.commit()
    conn.close()

# ===== EXPENSES =====
def get_all_expenses():
    conn = get_connection()
    rows = conn.execute("""SELECT expenses.*, cases.case_number, cases.subject
                           FROM expenses LEFT JOIN cases ON expenses.case_id=cases.id
                           ORDER BY expenses.expense_date DESC""").fetchall()
    conn.close()
    return rows

def add_expense(data):
    conn = get_connection()
    conn.execute("""INSERT INTO expenses (case_id,expense_type,amount,expense_date,description)
                    VALUES (?,?,?,?,?)""", data)
    conn.commit()
    conn.close()

def update_expense(exp_id, data):
    conn = get_connection()
    conn.execute("""UPDATE expenses SET case_id=?,expense_type=?,amount=?,expense_date=?,description=?
                    WHERE id=?""", (*data, exp_id))
    conn.commit()
    conn.close()

def delete_expense(exp_id):
    conn = get_connection()
    conn.execute("DELETE FROM expenses WHERE id=?", (exp_id,))
    conn.commit()
    conn.close()

# ===== POWERS =====
def get_all_powers():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM powers ORDER BY id DESC").fetchall()
    conn.close()
    return rows

def search_powers(query):
    conn = get_connection()
    rows = conn.execute("""SELECT * FROM powers WHERE power_number LIKE ? OR client_name LIKE ? OR attorney_name LIKE ?""",
                        (f'%{query}%',)*3).fetchall()
    conn.close()
    return rows

def add_power(data):
    conn = get_connection()
    conn.execute("""INSERT INTO powers (power_number,power_year,notary_office,client_name,attorney_name,power_type,power_date,notes,file_path)
                    VALUES (?,?,?,?,?,?,?,?,?)""", data)
    conn.commit()
    conn.close()

def update_power(power_id, data):
    conn = get_connection()
    conn.execute("""UPDATE powers SET power_number=?,power_year=?,notary_office=?,client_name=?,attorney_name=?,
                    power_type=?,power_date=?,notes=?,file_path=? WHERE id=?""", (*data, power_id))
    conn.commit()
    conn.close()

def delete_power(power_id):
    conn = get_connection()
    conn.execute("DELETE FROM powers WHERE id=?", (power_id,))
    conn.commit()
    conn.close()

# ===== ARCHIVE =====
def get_case_files(case_id):
    conn = get_connection()
    rows = conn.execute("SELECT * FROM archive_files WHERE case_id=? ORDER BY uploaded_at DESC", (case_id,)).fetchall()
    conn.close()
    return rows

def add_archive_file(case_id, file_name, file_path, category):
    conn = get_connection()
    conn.execute("INSERT INTO archive_files (case_id,file_name,file_path,category) VALUES (?,?,?,?)",
                 (case_id, file_name, file_path, category))
    conn.commit()
    conn.close()

def delete_archive_file(file_id):
    conn = get_connection()
    conn.execute("DELETE FROM archive_files WHERE id=?", (file_id,))
    conn.commit()
    conn.close()

# ===== DASHBOARD =====
def get_dashboard_stats():
    conn = get_connection()
    stats = {}
    stats['clients'] = conn.execute("SELECT COUNT(*) FROM clients").fetchone()[0]
    stats['cases'] = conn.execute("SELECT COUNT(*) FROM cases").fetchone()[0]
    from datetime import date
    today = date.today().isoformat()
    stats['upcoming_sessions'] = conn.execute(
        "SELECT COUNT(*) FROM sessions WHERE session_date >= ?", (today,)).fetchone()[0]
    row = conn.execute("SELECT SUM(total_fees), SUM(paid), SUM(remaining) FROM fees").fetchone()
    stats['total_fees'] = row[0] or 0
    stats['total_paid'] = row[1] or 0
    stats['total_remaining'] = row[2] or 0
    conn.close()
    return stats
