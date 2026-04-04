#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script sửa lỗi encoding tiếng Việt trong main.py
"""

# Read file
with open('main.py', 'r', encoding='utf-8-sig') as f:
    content = f.read()

# Thêm UTF-8 force vào đầu sau các import
code_to_add = '''# -*- coding: utf-8 -*-
# ============================================
# MAIN.PY - UNIFIED APPLICATION
# ============================================

# Force UTF-8 encoding for stdout/stderr
import sys
import io
try:
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8")
except:
    pass

'''

# Remove old header and add new
lines = content.split('\n')
new_lines = []
header_found = False
for i, line in enumerate(lines):
    if i == 0 and line.startswith('# -*- coding:'):
        new_lines.append('# -*- coding: utf-8 -*-')
        header_found = True
        continue
    if not header_found and line.startswith('# ==='):
        # Skip old comments
        continue
    if not header_found and 'File n' in line:
        continue
    if not header_found and 'Ph' in line and 'quy' in line:
        continue
    new_lines.append(line)

# Insert UTF-8 force after first line
content = '\n'.join(new_lines)

# Sửa các chuỗi tiếng Việt bị lỗi - mapping chính xác
replacements = [
    # Phần show_login_page
    ('"""Hi?n th? trang dang nh?p"""', '"""Hiển thị trang đăng nhập"""'),
    # Phần init_session_state
    ('"""Kh?i t?o session state chung"""', '"""Khởi tạo session state chung"""'),
    ('"""Ki?m tra dang nh?p v tr? v? role"""', '"""Kiểm tra đăng nhập và trả về role"""'),
    ('"""ang xu?t"""', '"""Đăng xuất"""'),
    # Phần show_account_management
    ('"""Hi?n th? tab qu?n l ti kho?n - dng chung cho admin v user"""', '"""Hiển thị tab quản lý tài khoản - dùng chung cho admin và user"""'),
    ('"?? H? th?ng qu?n l ti kho?n khng kh? d?ng."', '"⚠️ Hệ thống quản lý tài khoản không khả dụng."'),
    ('"### ?? Qu?n l ti kho?n"', '"### 👥 Quản lý tài khoản"'),
    ('"?? Thng bo', '"🔔 Thông báo'),
    ('"?  d?c"', '"✓ Đã đọc"'),
    ('["? Ti kho?n dang ho?t d?ng", "? Ti kho?n ch? ph duy?t", "? T?o ti kho?n tr?c ti?p"]', '["✅ Tài khoản đang hoạt động", "⏳ Tài khoản chờ phê duyệt", "➕ Tạo tài khoản trực tiếp"]'),
    ('"#### Ti kho?n dang ho?t d?ng"', '"#### Tài khoản đang hoạt động"'),
    ('"Chua c"', '"Chưa có"'),
    ('"?? "', '"💻 "'),
    ('"??"', '"✏️"'),
    ('"???"', '"🗑️"'),
    ('" xa!"', '"✅ Đã xóa!"'),
    ('"??"', '"🔒"'),
    ('" kha!"', '"✅ Đã khóa!"'),
    ('"Chua c ti kho?n no dang ho?t d?ng."', '"Chưa có tài khoản nào đang hoạt động."'),
    ('"#### Ti kho?n ch? ph duy?t"', '"#### Tài khoản chờ phê duyệt"'),
    ('"Khng c email"', '"Không có email"'),
    ('"?? "', '"📅 "'),
    ('"? "', '"✓ "'),
    ('" ch?p nh?n!"', '"✅ Đã chấp nhận!"'),
    ('"? "', '"✗ "'),
    ('" t? ch?i!"', '"✅ Đã từ chối!"'),
    ('"Khng c ti kho?n no dang ch? ph duy?t."', '"Không có tài khoản nào đang chờ phê duyệt."'),
    ('"#### T?o ti kho?n tr?c ti?p"', '"#### Tạo tài khoản trực tiếp"'),
    ('"?? Tn dang nh?p *"', '"👤 Tên đăng nhập *"'),
    ('"?? M?t kh?u *"', '"🔑 Mật khẩu *"'),
    ('"?? H? v tn *"', '"👤 Họ và tên *"'),
    ('"?? S? di?n tho?i"', '"📱 Số điện thoại"'),
    ('"?? Quy?n"', '"🔰 Quyền"'),
    ('"? T?o ti kho?n"', '"✅ Tạo tài khoản"'),
    ('"? Vui lng di?n d?y d? thng tin b?t bu?c!"', '"❌ Vui lòng điền đầy đủ thông tin bắt buộc!"'),
    ('"? M?t kh?u ph?i ct nh?t 6 k t?!"', '"❌ Mật khẩu phải có ít nhất 6 ký tự!"'),
    ('"? {message}"', '"✅ {message}"'),
    ('"? {message}"', '"❌ {message}"'),
    # Header comments
    ('"File ny ch?a 100% code t? app.py v app_dat.py"', '"File này chứa 100% code từ app.py và app_dat.py"'),
    ('"Phn quy?n: admin ? run_admin_app(), user ? run_user_app()"', '"Phân quyền: admin -> run_admin_app(), user -> run_user_app()"'),
]

for old, new in replacements:
    content = content.replace(old, new)

# Write back with pure UTF-8
with open('main.py', 'w', encoding='utf-8') as f:
    f.write(content)

print('Fixed Vietnamese encoding in main.py')
