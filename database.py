

import sqlite3
import os
import hashlib
import secrets

# Always use the project folder for the database
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
DB_NAME = os.path.join(DATA_DIR, "expenses.db")

os.makedirs(DATA_DIR, exist_ok=True)


def connect_db():
    conn = sqlite3.connect(DB_NAME)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


# ---------------- USER AUTHENTICATION ----------------

def hash_password(password, salt=None):
    if salt is None:
        salt = secrets.token_hex(16)

    hashed = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        200000
    ).hex()

    return salt, hashed


def verify_password(password, salt, stored_hash):
    _, entered_hash = hash_password(password, salt)
    return secrets.compare_digest(entered_hash, stored_hash)


def create_user_table():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_salt TEXT NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()


def register_user(full_name, username, email, password):
    conn = connect_db()
    cursor = conn.cursor()

    try:
        salt, hashed_password = hash_password(password)

        cursor.execute("""
            INSERT INTO users
            (full_name, username, email, password_salt, password_hash)
            VALUES (?, ?, ?, ?, ?)
        """, (
            full_name.strip(),
            username.strip().lower(),
            email.strip().lower(),
            salt,
            hashed_password
        ))

        user_id = cursor.lastrowid

        # Assign old, unclaimed records to the first new account.
        # This preserves records from the previous single-user app.
        cursor.execute("""
            UPDATE expenses
            SET user_id = ?
            WHERE user_id IS NULL
        """, (user_id,))

        cursor.execute("""
            UPDATE budgets
            SET user_id = ?
            WHERE user_id IS NULL
        """, (user_id,))

        conn.commit()
        return True, "Account created successfully!"

    except sqlite3.IntegrityError:
        conn.rollback()
        return False, "Username or email already exists. Please use another."

    finally:
        conn.close()


def login_user(username, password):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, full_name, username, email,
               password_salt, password_hash
        FROM users
        WHERE username = ? OR email = ?
    """, (
        username.strip().lower(),
        username.strip().lower()
    ))

    user = cursor.fetchone()
    conn.close()

    if user and verify_password(password, user[4], user[5]):
        return {
            "id": user[0],
            "full_name": user[1],
            "username": user[2],
            "email": user[3]
        }

    return None


# ---------------- DATABASE INITIALIZATION ----------------

def create_table():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            date TEXT NOT NULL,
            description TEXT,
            payment_method TEXT DEFAULT 'Not specified',
            expense_type TEXT DEFAULT 'Not specified'
        )
    """)

    cursor.execute("PRAGMA table_info(expenses)")
    columns = [column[1] for column in cursor.fetchall()]

    if "payment_method" not in columns:
        cursor.execute("""
            ALTER TABLE expenses
            ADD COLUMN payment_method TEXT DEFAULT 'Not specified'
        """)

    if "expense_type" not in columns:
        cursor.execute("""
            ALTER TABLE expenses
            ADD COLUMN expense_type TEXT DEFAULT 'Not specified'
        """)

    if "user_id" not in columns:
        cursor.execute("""
            ALTER TABLE expenses
            ADD COLUMN user_id INTEGER REFERENCES users(id)
        """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS budgets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            month TEXT NOT NULL,
            amount REAL NOT NULL
        )
    """)

    cursor.execute("PRAGMA table_info(budgets)")
    budget_columns = [column[1] for column in cursor.fetchall()]

    if "user_id" not in budget_columns:
        cursor.execute("""
            ALTER TABLE budgets
            ADD COLUMN user_id INTEGER REFERENCES users(id)
        """)

    # Ensure each user can have one budget per month
    # Migrate the old budget table if month was globally unique
    indexes = cursor.execute(
        "PRAGMA index_list(budgets)"
    ).fetchall()

    for index in indexes:
        if index[2]:  # Check whether the index is unique
            index_name = index[1]
            index_columns = [
                row[2] for row in cursor.execute(
                    f'PRAGMA index_info("{index_name}")'
                ).fetchall()
            ]

            if index_columns == ["month"]:
                cursor.execute("""
                    CREATE TABLE budgets_new (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        month TEXT NOT NULL,
                        amount REAL NOT NULL,
                        user_id INTEGER REFERENCES users(id)
                    )
                """)

                cursor.execute("""
                    INSERT INTO budgets_new (id, month, amount, user_id)
                    SELECT id, month, amount, user_id
                    FROM budgets
                """)

                cursor.execute("DROP TABLE budgets")
                cursor.execute(
                    "ALTER TABLE budgets_new RENAME TO budgets"
                )
                break

    # One budget per user per month
    cursor.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS unique_user_month_budget
        ON budgets(user_id, month)
        WHERE user_id IS NOT NULL
    """)

    conn.commit()
    conn.close()


def initialize_database():
    create_user_table()
    create_table()


# ---------------- EXPENSE MANAGEMENT ----------------

def add_expense(user_id, amount, category, date,
                description, payment_method, expense_type):

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO expenses
        (user_id, amount, category, date, description,
         payment_method, expense_type)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        user_id, amount, category, date, description,
        payment_method, expense_type
    ))

    conn.commit()
    conn.close()


def get_expenses(user_id):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, amount, category, date, description,
               payment_method, expense_type
        FROM expenses
        WHERE user_id = ?
        ORDER BY date DESC, id DESC
    """, (user_id,))

    expenses = cursor.fetchall()
    conn.close()

    return expenses


def update_expense(user_id, expense_id, amount, category,
                   date, description, payment_method, expense_type):

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE expenses
        SET amount = ?, category = ?, date = ?,
            description = ?, payment_method = ?, expense_type = ?
        WHERE id = ? AND user_id = ?
    """, (
        amount, category, date, description,
        payment_method, expense_type, expense_id, user_id
    ))

    conn.commit()
    updated = cursor.rowcount > 0
    conn.close()

    return updated


def delete_expense(user_id, expense_id):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM expenses
        WHERE id = ? AND user_id = ?
    """, (expense_id, user_id))

    conn.commit()
    deleted = cursor.rowcount > 0
    conn.close()

    return deleted


# ---------------- MONTHLY BUDGET ----------------

def set_budget(user_id, month, amount):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO budgets (user_id, month, amount)
        VALUES (?, ?, ?)
        ON CONFLICT(user_id, month)
        WHERE user_id IS NOT NULL
        DO UPDATE SET amount = excluded.amount
    """, (user_id, month, amount))

    conn.commit()
    conn.close()


def get_budget(user_id, month):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT amount
        FROM budgets
        WHERE user_id = ? AND month = ?
    """, (user_id, month))

    result = cursor.fetchone()
    conn.close()

    return result[0] if result else 0.0





