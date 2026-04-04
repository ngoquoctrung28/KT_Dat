#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script sửa lỗi encoding tiếng Việt triệt để
"""
import re

# Read file
with open('main.py', 'rb') as f:
    raw = f.read()

# Decode with error handling
text = raw.decode('utf-8', errors='replace')

# Các mapping chính xác để sửa lỗi
def smart_replace(text):
    """Thay thế thông minh các ký tự bị lỗi"""
    
    # Tìm các pattern bị lỗi và thay thế
    # Lỗi: ? khi đọc từ UTF-8 bị hỏng
    
    # Các từ tiếng Việt thường gặp trong file
    patterns = [
        # Có dấu ? đại diện cho các chữ cái tiếng Việt bị lỗi
        ('File n.y ch.a', 'File này chứa'),
        ('app.py v. app_dat.py', 'app.py và app_dat.py'),
        ('Ph.n quy.n', 'Phân quyền'),
        ('Ki.m tra dang nh.p v', 'Kiểm tra đăng nhập và'),
        ('tr. v. role', 'trả về role'),
        ('Th.m ki.m tra user t. database n.u c.', 'Thêm kiểm tra user từ database nếu có'),
        ('.ang xu.t', 'Đăng xuất'),
        ('Hi.n th. tab qu.n l. t.i kho.n', 'Hiển thị tab quản lý tài khoản'),
        ('d.ng chung cho admin v. user', 'dùng chung cho admin và user'),
        ('H. th.ng qu.n l. t.i kho.n kh.ng kh. d.ng', 'Hệ thống quản lý tài khoản không khả dụng'),
        ('Qu.n l. t.i kho.n', 'Quản lý tài khoản'),
        ('Th.ng b.o', 'Thông báo'),
        ('. d.c', 'Đã đọc'),
        ('T.i kho.n dang ho.t d.ng', 'Tài khoản đang hoạt động'),
        ('T.i kho.n ch. ph. duy.t', 'Tài khoản chờ phê duyệt'),
        ('T.o t.i kho.n tr.c ti.p', 'Tạo tài khoản trực tiếp'),
        ('Chua c.', 'Chưa có'),
        ('..', '💻'),
        ('..', '✏️'),
        ('...', '🗑️'),
        ('.. x.a', '✅ Đã xóa'),
        ('..', '🔒'),
        ('.. kha', '✅ Đã khóa'),
        ('Chua c. t.i kho.n n.o dang ho.t d.ng', 'Chưa có tài khoản nào đang hoạt động'),
        ('Kh.ng c. email', 'Không có email'),
        ('..', '📅'),
        ('. ', '✓ '),
        ('ch.p nh.n', 'chấp nhận'),
        ('t. ch.i', 'từ chối'),
        ('Kh.ng c. t.i kho.n n.o dang ch. ph. duy.t', 'Không có tài khoản nào đang chờ phê duyệt'),
        ('T.n dang nh.p', 'Tên đăng nhập'),
        ('Nh.p username', 'Nhập username'),
        ('M.t kh.u', 'Mật khẩu'),
        ('Nh.p m.t kh.u', 'Nhập mật khẩu'),
        ('H. v. t.n', 'Họ và tên'),
        ('Nh.p h. t.n d.y d.', 'Nhập họ tên đầy đủ'),
        ('S. di.n tho.i', 'Số điện thoại'),
        ('Nh.p s. di.n tho.i', 'Nhập số điện thoại'),
        ('Quy.n', 'Quyền'),
        ('T.o t.i kho.n', 'Tạo tài khoản'),
        ('Vui l.ng di.n d.y d. th.ng tin b.t bu.c', 'Vui lòng điền đầy đủ thông tin bắt buộc'),
        ('M.t kh.u ph.i c. t nh.t 6 k. t.', 'Mật khẩu phải có ít nhất 6 ký tự'),
    ]
    
    for old, new in patterns:
        text = text.replace(old, new)
    
    return text

# Sửa toàn bộ text
fixed_text = smart_replace(text)

# Thêm UTF-8 force vào đầu file nếu chưa có
utf8_force = '''# -*- coding: utf-8 -*-

# Force UTF-8 for stdout/stderr
import sys
import io
try:
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8")
except:
    pass

'''

if 'sys.stdout = io.TextIOWrapper' not in fixed_text:
    # Thêm vào sau dòng # -*- coding: utf-8 -*-
    lines = fixed_text.split('\n')
    new_lines = [lines[0]]  # Keep encoding declaration
    new_lines.append('')  # Empty line
    new_lines.extend(utf8_force.split('\n')[2:])  # Add UTF-8 force (skip first 2 lines which are duplicate)
    
    # Tìm dòng bắt đầu import thực sự
    for i, line in enumerate(lines[1:], 1):
        if line.startswith('import ') and 'io' not in line and 'sys' not in line:
            new_lines.extend(lines[i:])
            break
    
    fixed_text = '\n'.join(new_lines)

# Write back
with open('main.py', 'w', encoding='utf-8') as f:
    f.write(fixed_text)

print('Fixed Vietnamese encoding comprehensively')
