import sqlite3

conn = sqlite3.connect("database.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS requests (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tracking_id TEXT,
    employee_name TEXT,
    email TEXT,
    department TEXT,
    quantity INTEGER,
    status TEXT,
    request_date TEXT,
    approval_date TEXT
)
""")

conn.commit()
conn.close()

print("Database and table created successfully!!!!!")