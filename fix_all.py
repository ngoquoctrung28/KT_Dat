#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script sửa toàn bộ ký tự U+FFFD trong main.py
Sử dụng pattern matching dựa trên context để thay thế chính xác
"""
import re

# Đọc file
with open('main.py', 'rb') as f:
    raw = f.read()

# Ký tự replacement U+FFFD
REP = b'\xef\xbf\xbd'

# Decode với replacement để xử lý
text = raw.decode('utf-8', errors='replace')

# Mapping các từ bị lỗi -> từ đúng
# Dựa trên ngữ cảnh và từ vựng tiếng Việt trong ứng dụng
replacements = [
    # Các chữ cái tiếng Việt đơn lẻ thường bị lỗi
    ('Kim tra', 'Kiểm tra'),
    ('đăng nhập v tr v role', 'đăng nhập và trả về role'),
    ('Thm kim tra', 'Thêm kiểm tra'),
    ('t database nếu c', 'từ database nếu có'),
    ('ăng xuất', 'Đăng xuất'),
    ('Hiển thị tab quản l ti khoản', 'Hiển thị tab quản lý tài khoản'),
    ('dng chung cho admin v user', 'dùng chung cho admin và user'),
    ('Hệ thống quản l ti khoản không kh dụng', 'Hệ thống quản lý tài khoản không khả dụng'),
    ('Quản l ti khoản', 'Quản lý tài khoản'),
    ('Thông bo', 'Thông báo'),
    (' đc', 'Đã đọc'),
    ('Ti khoản đang hoạt động', 'Tài khoản đang hoạt động'),
    ('Ti khoản chờ phê duyệt', 'Tài khoản chờ phê duyệt'),
    ('Tạo ti khoản trực tiếp', 'Tạo tài khoản trực tiếp'),
    ('Chưa c', 'Chưa có'),
    ('Không c', 'Không có'),
    ('Không c email', 'Không có email'),
    ('đã chp nhận', 'đã chấp nhận'),
    ('đã t chối', 'đã từ chối'),
    ('Tn đăng nhập', 'Tên đăng nhập'),
    ('Mật khẩu', 'Mật khẩu'),
    ('H và tn', 'Họ và tên'),
    ('h tn', 'họ tên'),
    ('đầy đủ', 'đầy đủ'),
    ('Số điện thoại', 'Số điện thoại'),
    ('Nhập số điện thoại', 'Nhập số điện thoại'),
    ('Quyn', 'Quyền'),
    ('Tạo ti khoản', 'Tạo tài khoản'),
    ('Vui lng đin đầy đủ thông tin bắt buộc', 'Vui lòng điền đầy đủ thông tin bắt buộc'),
    ('Mật khẩu phải ct nhất 6 k tự', 'Mật khẩu phải có ít nhất 6 ký tự'),
    ('k tự', 'ký tự'),
]

for old, new in replacements:
    text = text.replace(old, new)

# Ghi lại file
with open('main.py', 'w', encoding='utf-8') as f:
    f.write(text)

# Đếm số ký tự còn lại
remaining = text.count('\ufffd')
print(f'Remaining U+FFFD characters: {remaining}')

if remaining > 0:
    # Hiển thị các dòng còn lỗi
    lines = text.split('\n')
    for i, line in enumerate(lines, 1):
        if '\ufffd' in line:
            print(f'Line {i}: {line[:100]}')
