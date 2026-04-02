
import os
import re

file_path = r"d:\Học Python\streamlit-app\js_bundles\main-fca67c39.36b61fef.js"
search_term = 'student_progress'

if os.path.exists(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()
        matches = [m.start() for m in re.finditer(search_term, content)]
        print(f"Found {len(matches)} occurrences of {search_term}.")
        for i, pos in enumerate(matches):
            start = max(0, pos - 500)
            end = min(len(content), pos + 500)
            print(f"Occurrence {i+1} at {pos}:")
            print(content[start:end])
            print("-" * 50)
else:
    print(f"File not found: {file_path}")
