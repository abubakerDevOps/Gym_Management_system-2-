
import sqlite3
import hashlib
import os
from datetime import datetime, timedelta

from config import DB_NAME, DEFAULT_ADMIN_USERNAME, DEFAULT_ADMIN_PASSWORD


def get_db_path():
    """Store the DB file next to this script, regardless of working directory."""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_dir, DB_NAME)


def get_connection():
    conn = sqlite3.connect(get_db_path())
    conn.execute("PRAGMA foreign_keys = ON")
    conn.row_factory = sqlite3.Row
    return conn


def hash_password(password: str) -> str:
    """One-way hash so plaintext passwords are never stored."""
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def init_db():
    """Create all tables (if they don't already exist) and seed a default admin."""
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS admins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS members (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT,
            email TEXT,
            gender TEXT,
            age INTEGER,
            address TEXT,
            plan TEXT NOT NULL,
            join_date TEXT NOT NULL,
            expiry_date TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Active'
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            member_id INTEGER NOT NULL,
            amount REAL NOT NULL,
            plan TEXT,
            method TEXT,
            payment_date TEXT NOT NULL,
            FOREIGN KEY (member_id) REFERENCES members(id) ON DELETE CASCADE
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            member_id INTEGER NOT NULL,
            check_in_date TEXT NOT NULL,
            check_in_time TEXT NOT NULL,
            FOREIGN KEY (member_id) REFERENCES members(id) ON DELETE CASCADE
        )
    """)

    conn.commit()

    # Seed default admin only if no admin accounts exist yet
    cur.execute("SELECT COUNT(*) FROM admins")
    if cur.fetchone()[0] == 0:
        cur.execute(
            "INSERT INTO admins (username, password_hash) VALUES (?, ?)",
            (DEFAULT_ADMIN_USERNAME, hash_password(DEFAULT_ADMIN_PASSWORD)),
        )
        conn.commit()

    conn.close()


# ---------------------------------------------------------------------------
# Auth
# ---------------------------------------------------------------------------

def verify_login(username: str, password: str) -> bool:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT password_hash FROM admins WHERE username = ?", (username,))
    row = cur.fetchone()
    conn.close()
    if row is None:
        return False
    return row["password_hash"] == hash_password(password)


# ---------------------------------------------------------------------------
# Members
# ---------------------------------------------------------------------------

def add_member(name, phone, email, gender, age, address, plan, duration_days):
    join_date = datetime.now().date()
    expiry_date = join_date + timedelta(days=duration_days)
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO members (name, phone, email, gender, age, address, plan,
                              join_date, expiry_date, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'Active')
    """, (name, phone, email, gender, age, address, plan,
          join_date.isoformat(), expiry_date.isoformat()))
    member_id = cur.lastrowid
    conn.commit()
    conn.close()
    return member_id


def update_member(member_id, name, phone, email, gender, age, address):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        UPDATE members
        SET name = ?, phone = ?, email = ?, gender = ?, age = ?, address = ?
        WHERE id = ?
    """, (name, phone, email, gender, age, address, member_id))
    conn.commit()
    conn.close()


def delete_member(member_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM members WHERE id = ?", (member_id,))
    conn.commit()
    conn.close()


def renew_membership(member_id, plan, duration_days):
    """Extend from today (or from the existing expiry if it's still in the future)."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT expiry_date FROM members WHERE id = ?", (member_id,))
    row = cur.fetchone()
    today = datetime.now().date()
    current_expiry = datetime.fromisoformat(row["expiry_date"]).date() if row else today
    base_date = current_expiry if current_expiry > today else today
    new_expiry = base_date + timedelta(days=duration_days)

    cur.execute("""
        UPDATE members SET plan = ?, expiry_date = ?, status = 'Active' WHERE id = ?
    """, (plan, new_expiry.isoformat(), member_id))
    conn.commit()
    conn.close()
    return new_expiry


def refresh_member_statuses():
    """Mark any member whose expiry date has passed as 'Expired'. Call on app load."""
    conn = get_connection()
    cur = conn.cursor()
    today = datetime.now().date().isoformat()
    cur.execute("""
        UPDATE members SET status = 'Expired'
        WHERE expiry_date < ? AND status != 'Expired'
    """, (today,))
    conn.commit()
    conn.close()


def get_all_members(search_term=None):
    conn = get_connection()
    cur = conn.cursor()
    if search_term:
        like = f"%{search_term}%"
        cur.execute("""
            SELECT * FROM members
            WHERE name LIKE ? OR phone LIKE ? OR CAST(id AS TEXT) LIKE ?
            ORDER BY id DESC
        """, (like, like, like))
    else:
        cur.execute("SELECT * FROM members ORDER BY id DESC")
    rows = cur.fetchall()
    conn.close()
    return rows


def get_member_by_id(member_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM members WHERE id = ?", (member_id,))
    row = cur.fetchone()
    conn.close()
    return row


def count_members_by_status():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM members WHERE status = 'Active'")
    active = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM members")
    total = cur.fetchone()[0]
    conn.close()
    return active, total


def get_members_expiring_soon(days=7):
    conn = get_connection()
    cur = conn.cursor()
    today = datetime.now().date()
    soon = today + timedelta(days=days)
    cur.execute("""
        SELECT * FROM members
        WHERE expiry_date BETWEEN ? AND ? AND status = 'Active'
        ORDER BY expiry_date ASC
    """, (today.isoformat(), soon.isoformat()))
    rows = cur.fetchall()
    conn.close()
    return rows


# ---------------------------------------------------------------------------
# Payments
# ---------------------------------------------------------------------------

def add_payment(member_id, amount, plan, method):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO payments (member_id, amount, plan, method, payment_date)
        VALUES (?, ?, ?, ?, ?)
    """, (member_id, amount, plan, method, datetime.now().isoformat(timespec="seconds")))
    payment_id = cur.lastrowid
    conn.commit()
    conn.close()
    return payment_id


def get_all_payments(search_term=None):
    conn = get_connection()
    cur = conn.cursor()
    query = """
        SELECT payments.id, members.name AS member_name, payments.member_id,
               payments.amount, payments.plan, payments.method, payments.payment_date
        FROM payments
        JOIN members ON members.id = payments.member_id
    """
    if search_term:
        query += " WHERE members.name LIKE ? "
        query += " ORDER BY payments.id DESC"
        cur.execute(query, (f"%{search_term}%",))
    else:
        query += " ORDER BY payments.id DESC"
        cur.execute(query)
    rows = cur.fetchall()
    conn.close()
    return rows


def get_today_revenue():
    conn = get_connection()
    cur = conn.cursor()
    today = datetime.now().date().isoformat()
    cur.execute("""
        SELECT COALESCE(SUM(amount), 0) FROM payments
        WHERE payment_date LIKE ?
    """, (f"{today}%",))
    total = cur.fetchone()[0]
    conn.close()
    return total


def get_monthly_revenue(months=6):
    """Returns list of (year-month, total) for the last `months` months."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT substr(payment_date, 1, 7) AS ym, SUM(amount) as total
        FROM payments
        GROUP BY ym
        ORDER BY ym DESC
        LIMIT ?
    """, (months,))
    rows = cur.fetchall()
    conn.close()
    return list(reversed(rows))


# ---------------------------------------------------------------------------
# Attendance
# ---------------------------------------------------------------------------

def mark_attendance(member_id):
    """Returns False if the member already checked in today (prevents duplicates)."""
    today = datetime.now().date().isoformat()
    now_time = datetime.now().strftime("%H:%M:%S")

    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT id FROM attendance WHERE member_id = ? AND check_in_date = ?
    """, (member_id, today))
    if cur.fetchone() is not None:
        conn.close()
        return False

    cur.execute("""
        INSERT INTO attendance (member_id, check_in_date, check_in_time)
        VALUES (?, ?, ?)
    """, (member_id, today, now_time))
    conn.commit()
    conn.close()
    return True


def get_today_attendance():
    conn = get_connection()
    cur = conn.cursor()
    today = datetime.now().date().isoformat()
    cur.execute("""
        SELECT attendance.id, members.id AS member_id, members.name,
               attendance.check_in_time
        FROM attendance
        JOIN members ON members.id = attendance.member_id
        WHERE attendance.check_in_date = ?
        ORDER BY attendance.check_in_time DESC
    """, (today,))
    rows = cur.fetchall()
    conn.close()
    return rows


def get_today_attendance_count():
    conn = get_connection()
    cur = conn.cursor()
    today = datetime.now().date().isoformat()
    cur.execute("SELECT COUNT(*) FROM attendance WHERE check_in_date = ?", (today,))
    count = cur.fetchone()[0]
    conn.close()
    return count
