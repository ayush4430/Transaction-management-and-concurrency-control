# app.py
from flask import Flask, render_template, request, redirect, url_for
from db_logic import Transaction
import sqlite3

app = Flask(__name__)
DATABASE_FILE = 'bank.db'

def get_db_state():
    """Helper function to fetch the current state of all accounts from the database."""
    conn = sqlite3.connect(DATABASE_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT id, balance FROM accounts ORDER BY id")
    accounts = cursor.fetchall()
    conn.close()
    return {account[0]: account[1] for account in accounts}

def parse_commands(commands_str):
    """Parses the user's text commands into a structured format."""
    parsed = []
    for line in commands_str.strip().split('\n'):
        line = line.strip()
        if not line: continue
        try:
            op, parts = line[0].upper(), line[2:-1].split(',')
            item = parts[0].strip()
            if op == 'R':
                parsed.append(('R', item))
            elif op == 'W':
                value = int(parts[1].strip())
                parsed.append(('W', item, value))
        except Exception:
            # For this 50% version, we ignore parsing errors.
            # The final version will handle this gracefully.
            pass
    return parsed

# --- Key Concept: Flask Routing ---
@app.route('/')
def index():
    """Serves the main web page (index.html)."""
    return render_template('index.html', db_state=get_db_state())

@app.route('/run', methods=['POST'])
def run_simulation():
    """
    This is the core of the simulation. It gets user commands,
    schedules them, and executes them.
    """
    t1_commands_str = request.form.get('transaction1')
    t2_commands_str = request.form.get('transaction2')

    t1_parsed = parse_commands(t1_commands_str)
    t2_parsed = parse_commands(t2_commands_str)

    # --- Key Concept: A Simple Interleaved Scheduler ---
    # This scheduler mimics concurrent execution by mixing the commands
    # from both transactions. This is what will reveal the concurrency problems.
    schedule = []
    len1, len2 = len(t1_parsed), len(t2_parsed)
    for i in range(max(len1, len2)):
        if i < len1: schedule.append((1, t1_parsed[i]))
        if i < len2: schedule.append((2, t2_parsed[i]))

    # Create transaction objects
    t1 = Transaction(1)
    t2 = Transaction(2)
    transactions = {1: t1, 2: t2}
    
    # Execute the interleaved schedule
    for tid, command in schedule:
        current_t = transactions[tid]
        op, item, *value = command
        if op == 'R':
            current_t.read(item)
        elif op == 'W':
            # This is a simplified logic to demonstrate the problem
            # To demonstrate a lost update, we must perform a read, calculate a new
            # value, and then write it. The value from the user's W(A, val) command
            # will be treated as the amount to add/subtract.
            # For example, W(A, -500) means "subtract 500 from A".
            current_balance = current_t.read(item)
            if current_balance is not None:
                amount_to_change = value[0]
                new_balance = current_balance + amount_to_change
                current_t.write(item, new_balance)
            
    # Commit both transactions after all operations are done
    t1.commit()
    t2.commit()
    
    combined_log = t1.log + t2.log
    
    return render_template('index.html', 
                           log_output="\n".join(combined_log), 
                           db_state=get_db_state(),
                           t1_text=t1_commands_str,
                           t2_text=t2_commands_str)

@app.route('/reset', methods=['POST'])
def reset_database():
    """Resets the database to its initial state."""
    # Re-running the setup logic ensures a clean slate,
    # removing any extra accounts that might have been added.
    conn = sqlite3.connect(DATABASE_FILE)
    cursor = conn.cursor()
    cursor.execute("DROP TABLE IF EXISTS accounts")
    cursor.execute('''
        CREATE TABLE accounts (
            id TEXT PRIMARY KEY,
            balance REAL NOT NULL
        )''')
    cursor.execute("INSERT INTO accounts (id, balance) VALUES ('A', 10000)")
    cursor.execute("INSERT INTO accounts (id, balance) VALUES ('B', 5000)")
    conn.commit()
    conn.close()
    return redirect(url_for('index'))