import sqlite3

# Connect to database
conn = sqlite3.connect('finguard.db')
cursor = conn.cursor()

# Add new columns
try:
    cursor.execute('ALTER TABLE ipos ADD COLUMN financials TEXT')
    print("Added financials column")
except sqlite3.OperationalError as e:
    print(f"financials column: {e}")

try:
    cursor.execute('ALTER TABLE ipos ADD COLUMN gmp_history TEXT')
    print("Added gmp_history column")
except sqlite3.OperationalError as e:
    print(f"gmp_history column: {e}")

conn.commit()
conn.close()
print("Migration completed!")
