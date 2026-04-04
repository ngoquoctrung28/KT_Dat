
import os
import json
import sqlite3
import pandas as pd
from pathlib import Path

# Paths
DB_PATH = Path('d:/Học Python/streamlit-app/KT_Dat/data/users.db')
BACKUP_DIR = Path('d:/Học Python/streamlit-app/KT_Dat/backup_data')
STUDENT_TABLE_FILE = BACKUP_DIR / "student_table.json"
DAT_TABLE_FILE = BACKUP_DIR / "dat_table.json"
LT_TABLE_FILE = BACKUP_DIR / "report_lt_1.json"
CABIN_TABLE_FILE = BACKUP_DIR / "report_cabin_1.json"

def migrate():
    if not DB_PATH.exists():
        print(f"Database not found at {DB_PATH}. Run app first to init.")
        return

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # 1. Migrate Students
    if STUDENT_TABLE_FILE.exists():
        print("Migrating students...")
        with open(STUDENT_TABLE_FILE, 'r', encoding='utf-8') as f:
            students = json.load(f)
            for s in students:
                cccd = str(s.get('CCCD', '')).strip()
                name = str(s.get('Họ và tên', '')).strip()
                if not name: continue
                
                cursor.execute('''
                    INSERT OR IGNORE INTO students (cccd, full_name, dob, address, instructor)
                    VALUES (?, ?, ?, ?, ?)
                ''', (cccd, name, s.get('Ngày sinh'), s.get('Địa chỉ'), s.get('Thầy')))
    
    # 2. Migrate DAT Records
    if DAT_TABLE_FILE.exists():
        print("Migrating DAT records...")
        with open(DAT_TABLE_FILE, 'r', encoding='utf-8') as f:
            dat_records = json.load(f)
            for r in dat_records:
                cursor.execute('''
                    INSERT INTO dat_records 
                    (student_cccd, student_name, student_id_code, course_name, course_code, total_km, total_hours, night_hours, status)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    str(r.get('CCCD', '')).strip(),
                    r.get('Họ và tên'),
                    r.get('Mã học viên'),
                    r.get('Khóa'),
                    r.get('Mã khoá'),
                    r.get('Tổng km') or 0,
                    r.get('Tổng giờ') or 0,
                    r.get('Đêm') or 0,
                    r.get('Trạng thái') or 'Không đạt'
                ))

    # 3. Migrate LT Records
    if LT_TABLE_FILE.exists():
        print("Migrating LT records...")
        with open(LT_TABLE_FILE, 'r', encoding='utf-8') as f:
            lt_records = json.load(f)
            for r in lt_records:
                cursor.execute('''
                    INSERT INTO lt_records (student_cccd, course_name, score, status)
                    VALUES (?, ?, ?, ?)
                ''', (
                    str(r.get('CCCD', '')).strip() if 'CCCD' in r else '', # Use logic to find CCCD if missing?
                    r.get('Khóa'),
                    r.get('Điểm'),
                    r.get('Trạng thái')
                ))

    # 4. Migrate CABIN Records
    if CABIN_TABLE_FILE.exists():
        print("Migrating CABIN records...")
        with open(CABIN_TABLE_FILE, 'r', encoding='utf-8') as f:
            cabin_records = json.load(f)
            for r in cabin_records:
                cursor.execute('''
                    INSERT INTO cabin_records (student_cccd, course_name, hours, lessons_count, notes)
                    VALUES (?, ?, ?, ?, ?)
                ''', (
                    str(r.get('CCCD', '')).strip(),
                    r.get('KHÓA'),
                    r.get('GIỜ HỌC'),
                    r.get('SỐ BÀI HỌC'),
                    r.get('GHI CHÚ')
                ))

    conn.commit()
    conn.close()
    print("Migration complete!")

if __name__ == '__main__':
    migrate()
