# setup_database.py
import sqlite3

# This script creates the database file and the necessary table.
# It ensures a clean state for your simulation.

# Connect to the database file (it will be created if it doesn't exist)
conn = sqlite3.connect('bank.db')
cursor = conn.cursor()

# --- Key Concept: Database Schema ---
# We define the structure of our 'accounts' table.
# - id: The primary key for the account (e.g., 'A', 'B').
# - balance: The amount of money in the account.
cursor.execute('''
CREATE TABLE IF NOT EXISTS accounts (
    id TEXT PRIMARY KEY,
    balance REAL NOT NULL
)
''')

# --- Key Concept: Initial State ---
# We set a known starting state for the database so we can test our transactions.
cursor.execute("DELETE FROM accounts")
cursor.execute("INSERT INTO accounts (id, balance) VALUES ('A', 10000)")
cursor.execute("INSERT INTO accounts (id, balance) VALUES ('B', 5000)")

# Save the changes and close the connection
conn.commit()
conn.close()

print("Database 'bank.db' initialized successfully.")