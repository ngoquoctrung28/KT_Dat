
import sqlite3
import os

try:
    conn = sqlite3.connect('data/users.db')
    c = conn.cursor()
    c.execute('SELECT COUNT(*) FROM students')
    print(f'Students in DB: {c.fetchone()[0]}')
    c.execute('SELECT COUNT(*) FROM dat_records')
    print(f'DAT Records in DB: {c.fetchone()[0]}')
    conn.close()
except Exception as e:
    print(f'Error: {e}')

print(f'Page Tra_cuu_DAT exists: {os.path.exists("pages/Tra_cuu_DAT.py")}')
