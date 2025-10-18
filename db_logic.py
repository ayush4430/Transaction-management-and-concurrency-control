# db_logic.py
import sqlite3

# The path to our shared database file.
DATABASE_FILE = 'bank.db'

class Transaction:
    """
    Represents a single transaction that interacts with the SQLite database.
    Each transaction has its own database connection to simulate separate user sessions.
    """
    def __init__(self, transaction_id):
        self.transaction_id = transaction_id
        # Each transaction gets its own connection to the database.
        self.conn = sqlite3.connect(DATABASE_FILE)
        self.cursor = self.conn.cursor()
        self.log = [] # A list to store a history of operations for display.
        self.log.append(f"--- Transaction T{self.transaction_id} started. ---")

    def read(self, item_id):
        """Reads a value from the database using a SQL SELECT query."""
        # --- Key Concept: SQL Read Operation ---
        self.cursor.execute("SELECT balance FROM accounts WHERE id = ?", (item_id,))
        result = self.cursor.fetchone() # Fetches the first row of the result.
        
        if result:
            value = result[0] # The balance is the first column in the result.
            self.log.append(f"  > T{self.transaction_id} | READ  | {item_id:<5} | Value: {value}")
            return value
        return None

    def write(self, item_id, value):
        """Writes a value to the database using a SQL UPDATE query."""
        # --- Key Concept: SQL Write Operation ---
        # This only stages the change. It is not saved until commit() is called.
        self.cursor.execute("UPDATE accounts SET balance = ? WHERE id = ?", (value, item_id))
        self.log.append(f"  > T{self.transaction_id} | WRITE | {item_id:<5} | New Value: {value}")

    def commit(self):
        """Commits the transaction's changes, making them permanent."""
        # --- Key Concept: Commit (Durability from ACID) ---
        self.conn.commit()
        self.log.append(f"  > T{self.transaction_id} | COMMIT  | Changes applied to database.")
        self.close_connection()

    def abort(self):
        """Rolls back any uncommitted changes for the transaction."""
        # --- Key Concept: Abort/Rollback (Atomicity from ACID) ---
        self.conn.rollback()
        self.log.append(f"  > T{self.transaction_id} | ABORT   | Transaction cancelled.")
        self.close_connection()
        
    def close_connection(self):
        """Closes the database connection."""
        if self.conn:
            self.conn.close()
            self.conn = None