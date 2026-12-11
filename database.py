import sqlite3
import os

# Create database folder
os.makedirs("database", exist_ok=True)

# Connect to database
def connect_db():
    return sqlite3.connect("database/expenses.db")


# Create transactions table
def create_table():
    connection = connect_db()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            type TEXT NOT NULL,
            category TEXT NOT NULL,
            amount REAL NOT NULL,
            description TEXT
        )
    """)

    connection.commit()
    connection.close()

    print("Database created successfully!")


if __name__ == "__main__":
    create_table()