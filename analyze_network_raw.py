
import os
import json

log_file = r"d:\Học Python\streamlit-app\lms_network.json"

def search_raw_text(search_term):
    try:
        if not os.path.exists(log_file):
            return f"File not found: {log_file}"
            
        with open(log_file, "r", encoding="utf-8") as f:
            # We can't load the whole thing if it's too big, but let's try reading in chunks
            # Or just use `grep` via python
            chunk_size = 1024 * 1024 # 1MB
            count = 0
            while True:
                chunk = f.read(chunk_size)
                if not chunk: break
                if search_term.lower() in chunk.lower():
                    count += 1
                    # print context
                    pos = chunk.lower().find(search_term.lower())
                    start = max(0, pos - 200)
                    end = min(len(chunk), pos + 200)
                    print(f"Match found in chunk! Snippet:")
                    print(chunk[start:end])
                    print("-" * 50)
                    if count >= 3: break # Only show first 3
            
        return count
    except Exception as e:
        return f"Error: {e}"

search_raw_text("Theory")
