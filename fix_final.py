#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script sửa toàn bộ ký tự U+FFFD trong file
"""
import re

# Đọc file dưới dạng binary
with open('main.py', 'rb') as f:
    raw = f.read()

# Ký tự replacement U+FFFD trong UTF-8
REPLACEMENT_CHAR = b'\xef\xbf\xbd'

# Danh sách mapping các chuỗi bị lỗi -> chuỗi đúng
# Format: (pattern_bytes_with_replacement, replacement_bytes)
replacements = [
    # Dòng 41: Kiểm tra đăng nhập và trả về role
    (b'Ki\xe1\xbb\x83m tra \xc4\x91\xc4\x83ng nh\xe1\xba\xadp v' + REPLACEMENT_CHAR + b' tr\xe1\xba\xa3 v\xc3\xa0 role',
     b'Ki\xe1\xbb\x83m tra \xc4\x91\xc4\x83ng nh\xe1\xba\xadp v\xc3\xa0 tr\xe1\xba\xa3 v\xe1\xbb\x81 role'),
    
    # Dòng 44: Thêm kiểm tra user từ database nếu có
    (b'Th' + REPLACEMENT_CHAR + b'm ki?m tra user t',
     b'Th\xc3\xadm ki\xe1\xbb\x83m tra user t'),
    (b't? database n\xe1\xba\xbfu c' + REPLACEMENT_CHAR,
     b't\xe1\xbb\xab database n\xe1\xba\xbfu c\xc3\xb3'),
    
    # Dòng 48: Đăng xuất
    (b'"""' + REPLACEMENT_CHAR + b'ang xu?t"""',
     b'"""\xc4\x90\xc4\x83ng xu\xe1\xba\xa5t"""'),
    
    # Các chuỗi khác
    (b'Hi\xe1\xbb\x83n th\xe1\xbb\x8b tab qu?n l' + REPLACEMENT_CHAR + b' t' + REPLACEMENT_CHAR + b'i kho?n - d' + REPLACEMENT_CHAR,
     b'Hi\xe1\xbb\x83n th\xe1\xbb\x8b tab qu\xe1\xba\xa3n l\xc3\xbd t\xc3\xa0i kho\xe1\xba\xa3n - d\xc3\xb9ng'),
    
    (b'chung cho admin v' + REPLACEMENT_CHAR + b' user',
     b'chung cho admin v\xc3\xa0 user'),
    
    (b'H' + REPLACEMENT_CHAR + b' th' + REPLACEMENT_CHAR + b'ng qu?n l' + REPLACEMENT_CHAR + b' t' + REPLACEMENT_CHAR + b'i kho?n kh' + REPLACEMENT_CHAR + b'ng kh',
     b'H\xe1\xbb\x87 th\xe1\xbb\x91ng qu\xe1\xba\xa3n l\xc3\xbd t\xc3\xa0i kho\xe1\xba\xa3n kh\xc3\xb4ng kh'),
    
    (b'? d' + REPLACEMENT_CHAR + b'ng',
     b'? d\xe1\xbb\xa5ng'),
]

# Thực hiện thay thế
for old, new in replacements:
    raw = raw.replace(old, new)

# Ghi lại file
with open('main.py', 'wb') as f:
    f.write(raw)

# Đếm số ký tự còn lại
remaining = raw.count(REPLACEMENT_CHAR)
print(f'Fixed! Remaining U+FFFD characters: {remaining}')
