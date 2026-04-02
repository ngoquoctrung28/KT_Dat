
import json
import sys
import io

# Setup UTF-8 output for Windows
if sys.stdout.encoding != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

file_path = r"d:\Học Python\streamlit-app\courses.json"

with open(file_path, "r", encoding="utf-8") as f:
    courses = json.load(f)

print("Searching for 'Lý thuyết' or 'Theory' in courses.json...")
found = False
for iid, name in courses.items():
    if "lý thuyết" in name.lower() or "theory" in name.lower():
        print(f"IID: {iid}, Name: {name}")
        found = True

if not found:
    print("Not found in course names.")
