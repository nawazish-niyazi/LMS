import sqlite3
import os

class Database:
    def __init__(self, db_name="library.db"):
        self.db_name = db_name
        self.connect()

    def connect(self):
        """Connect to SQLite database and create tables if they don't exist."""
        try:
            self.conn = sqlite3.connect(self.db_name, check_same_thread=False)
            self.conn.row_factory = sqlite3.Row  # This allows accessing columns by name
            self.cursor = self.conn.cursor()
            self.create_tables()
        except sqlite3.Error as e:
            print(f"Database Error: {e}")
            return None

    def create_tables(self):
        """Create tables if they don't exist based on the design."""
        try:
            # Books Table
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS books (
                    book_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    author TEXT,
                    category TEXT,
                    isbn TEXT UNIQUE,
                    quantity INTEGER DEFAULT 0,
                    available INTEGER DEFAULT 0
                )
            """)

            # Members Table
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS members (
                    member_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT,
                    phone TEXT UNIQUE,
                    email TEXT,
                    membership_date DATE
                )
            """)

            # Users Table (Admin Users)
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE,
                    password TEXT,
                    role TEXT
                )
            """)

            # Issues Table
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS issues (
                    issue_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    book_id INTEGER,
                    member_id INTEGER,
                    issue_date DATE,
                    return_date DATE,
                    status TEXT,
                    FOREIGN KEY (book_id) REFERENCES books(book_id),
                    FOREIGN KEY (member_id) REFERENCES members(member_id)
                )
            """)

            # Fine Table
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS fines (
                    fine_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    issue_id INTEGER,
                    amount REAL,
                    status TEXT,
                    FOREIGN KEY (issue_id) REFERENCES issues(issue_id)
                )
            """)

            # Create default admin user if not exists
            self.cursor.execute("SELECT * FROM users WHERE username = 'admin'")
            if not self.cursor.fetchone():
                self.cursor.execute("INSERT INTO users (username, password, role) VALUES ('admin', 'admin123', 'Admin')")
            
            self.conn.commit()
        except sqlite3.Error as e:
            print(f"Table Creation Error: {e}")

    def _prepare_query(self, query):
        """Internal helper to convert MySQL-style %s to SQLite-style ?"""
        return query.replace('%s', '?')

    def execute_query(self, query, params=None):
        try:
            query = self._prepare_query(query)
            self.cursor.execute(query, params or ())
            self.conn.commit()
            return True
        except sqlite3.Error as e:
            print(f"Query Error: {e}")
            return False

    def fetch_all(self, query, params=None):
        try:
            query = self._prepare_query(query)
            self.cursor.execute(query, params or ())
            rows = self.cursor.fetchall()
            # Convert sqlite3.Row to regular dictionaries
            return [dict(row) for row in rows]
        except sqlite3.Error as e:
            print(f"Fetch Error: {e}")
            return []

    def fetch_one(self, query, params=None):
        try:
            query = self._prepare_query(query)
            self.cursor.execute(query, params or ())
            row = self.cursor.fetchone()
            # Convert sqlite3.Row to a regular dictionary
            return dict(row) if row else None
        except sqlite3.Error as e:
            print(f"Fetch One Error: {e}")
            return None

    def __del__(self):
        if hasattr(self, 'conn') and self.conn:
            self.conn.close()

