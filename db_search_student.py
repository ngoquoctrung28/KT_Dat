import sqlite3
import unicodedata

def normalize_nfc(s):
    if not s: return ""
    return unicodedata.normalize('NFC', str(s)).strip().lower()

def search_student(name):
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    
    # Check students table
    print(f"Searching for '{name}' in students table...")
    cursor.execute("SELECT cccd, full_name, dob FROM students")
    rows = cursor.fetchall()
    found = False
    for row in rows:
        if normalize_nfc(name) in normalize_nfc(row[1]):
            print(f"Found in students: {row}")
            found = True
            
    # Check dat_records table
    print(f"Searching for '{name}' in dat_records table...")
    cursor.execute("SELECT student_cccd, student_name, course_name FROM dat_records")
    rows = cursor.fetchall()
    for row in rows:
        if normalize_nfc(name) in normalize_nfc(row[1]):
            print(f"Found in dat_records: {row}")
            found = True
            
    if not found:
        print("Student not found in database.")
    conn.close()

if __name__ == "__main__":
    search_student("Lê Minh Huy")
