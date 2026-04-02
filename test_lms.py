import requests
from bs4 import BeautifulSoup
import sys

sys.stdout.reconfigure(encoding='utf-8')

session = requests.Session()
login_url = "https://shlxcgdbcantho.huelms.com/user/login"

print("1. Đang truy cập trang đăng nhập...")
resp = session.get(login_url)

print(f"Status code: {resp.status_code}")
print(f"URL: {resp.url}")
print(f"Độ dài HTML: {len(resp.text)}")

# Extract forms
soup = BeautifulSoup(resp.text, 'html.parser')
forms = soup.find_all('form')
print(f"\nTìm thấy {len(forms)} thẻ <form>")

if forms:
    for i, f in enumerate(forms):
        print(f"\nForm [{i}]: ID={f.get('id')}, Action={f.get('action')}")
        for p in f.find_all('input'):
            print(f"  Input: Name={p.get('name')}, Type={p.get('type')}, Value={p.get('value')}")
else:
    print("\nKhông có thẻ <form>. Thử in 1000 ký tự đầu HTML:")
    print(resp.text[:1000])
    print("\nTrang này có thể dùng React/Vue hoặc SPA. Kiểm tra script JS chứa API endpoint...")
    scripts = soup.find_all('script')
    for s in scripts:
        src = s.get('src')
        if src:
            print(f"  Script src: {src}")
