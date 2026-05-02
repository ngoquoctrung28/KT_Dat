import sqlite3
import os

def check_db(db_path):
    if not os.path.exists(db_path):
        print(f"{db_path} does not exist.")
        return
    
    print("Opening database...")
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        print("Connected.")
        
        # Get all tables
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        
        for table_name in tables:
            table_name = table_name[0]
            # print(f"  Table: {table_name}")
            
            # Search for 'Khaipro81' in all columns
            cursor.execute(f"PRAGMA table_info({table_name})")
            columns = [col[1] for col in cursor.fetchall()]
            
            for col in columns:
                query = f"SELECT * FROM {table_name} WHERE {col} LIKE ?"
                cursor.execute(query, ('%Khaipro81%',))
                results = cursor.fetchall()
                if results:
                    print("MATCH FOUND")
                    print(results)

        
        conn.close()
    except Exception as e:
        print(f"Error checking {db_path}: {e}")

def list_tables(db_path):
    if not os.path.exists(db_path): return
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        print(f"Tables in {os.path.basename(db_path)}: {tables}")
        conn.close()
    except Exception as e:
        print(f"Error: {e}")

list_tables(r"d:\Học Python\streamlit-app\KT_Dat\users.db")
list_tables(r"d:\Học Python\Xe TL\QL_TTCT\xe_tl_db.sqlite")
