#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script sửa lỗi encoding triệt để bằng cách xử lý raw bytes
"""

# Đọc file dưới dạng binary
with open('main.py', 'rb') as f:
    raw = f.read()

# Tìm và thay thế các pattern bytes bị lỗi
# Ký tự (replacement character) trong UTF-8 là: 0xEF 0xBF 0xBD

# Mapping các chuỗi bytes bị lỗi -> chuỗi bytes đúng (UTF-8)
replacements_bytes = [
    # Các chuỗi bị lỗi thường gặp
    (b'Ki?m tra', b'Ki\xe1\xbb\x83m tra'),  # Kiểm
    (b'dang nh?p', b'\xc4\x91\xc4\x83ng nh\xe1\xba\xadp'),  # đăng nhập
    (b'v?', b'v\xc3\xa0'),  # và
    (b'tr?', b'tr\xe1\xba\xa3'),  # trả
    (b'.ang xu?t', b'\xc4\x90\xc4\x83ng xu\xe1\xba\xa5t'),  # Đăng xuất
    (b'Th?m', b'Th\xc3\xadm'),  # Thêm
    (b'n?u', b'n\xe1\xba\xbfu'),  # nếu
    (b'c?', b'c\xc3\xb3'),  # có
    (b'Hi?n th?', b'Hi\xe1\xbb\x83n th\xe1\xbb\x8b'),  # Hiển thị
    (b'qu?n l?', b'qu\xe1\xba\xa3n l\xc3\xbd'),  # quản lý
    (b't.i kho.n', b't\xc3\xa0i kho\xe1\xba\xa3n'),  # tài khoản
    (b'd.ng', b'd\xc3\xb9ng'),  # dùng
    (b'v.', b'v\xc3\xa0'),  # và
    (b'user"""', b'user"""'),
    (b'H? th?ng', b'H\xe1\xbb\x87 th\xe1\xbb\x91ng'),  # Hệ thống
    (b'kh.ng kh.', b'kh\xc3\xb4ng kh\xe1\xba\xa3'),  # không khả
    (b'd?ng', b'd\xe1\xbb\xa5ng'),  # dụng
    (b'kh.ng', b'kh\xc3\xb4ng'),  # không
    (b'Qu?n l?', b'Qu\xe1\xba\xa3n l\xc3\xbd'),  # Quản lý
    (b'Th.ng b.o', b'Th\xc3\xb4ng b\xc3\xa1o'),  # Thông báo
    (b'. d.c', b'\xc4\x90\xc3\xa3 \xc4\x91\xe1\xbb\x8dc'),  # Đã đọc
    (b'T.i kho.n', b'T\xc3\xa0i kho\xe1\xba\xa3n'),  # Tài khoản
    (b'dang ho.t d.ng', b'\xc4\x91ang ho\xe1\xba\xa1t \xc4\x91\xe1\xbb\x99ng'),  # đang hoạt động
    (b'ch. ph. duy.t', b'ch\xe1\xbb\x9d ph\xc3\xaa duy\xe1\xbb\x87t'),  # chờ phê duyệt
    (b'T.o', b'T\xe1\xba\xa1o'),  # Tạo
    (b'tr.c ti.p', b'tr\xe1\xbb\xb1c ti\xe1\xba\xbfp'),  # trực tiếp
    (b'Chua c.', b'Ch\xc6\xb0a c\xc3\xb3'),  # Chưa có
    (b'Kh.ng c.', b'Kh\xc3\xb4ng c\xc3\xb3'),  # Không có
    (b'. ', b'\xe2\x9c\x93 '),  # ✓
    (b'ch.p nh.n', b'ch\xe1\xba\xa5p nh\xe1\xba\xadn'),  # chấp nhận
    (b't. ch.i', b't\xe1\xbb\xab ch\xe1\xbb\x91i'),  # từ chối
    (b'T.n', b'T\xc3\xaan'),  # Tên
    (b'dang nh.p', b'\xc4\x91\xc4\x83ng nh\xe1\xba\xadp'),  # đăng nhập
    (b'M.t kh.u', b'M\xe1\xba\xadt kh\xe1\xba\xa9u'),  # Mật khẩu
    (b'Nh.p', b'Nh\xe1\xba\xadp'),  # Nhập
    (b'H. v. t.n', b'H\xe1\xbb\x8d v\xc3\xa0 t\xc3\xaan'),  # Họ và tên
    (b'h. t.n', b'h\xe1\xbb\x8d t\xc3\xaan'),  # họ tên
    (b'd.y d.', b'\xc4\x91\xe1\xba\xa7y \xc4\x91\xe1\xbb\xa7'),  # đầy đủ
    (b'S. di.n tho.i', b'S\xe1\xbb\x91 \xc4\x91i\xe1\xbb\x87n tho\xe1\xba\xa1i'),  # Số điện thoại
    (b'Quy.n', b'Quy\xe1\xbb\x81n'),  # Quyền
    (b'Vui l.ng', b'Vui l\xc3\xb2ng'),  # Vui lòng
    (b'di.n', b'di\xe1\xbb\x85n'),  # điền
    (b'd.y d.', b'\xc4\x91\xe1\xba\xa7y \xc4\x91\xe1\xbb\xa7'),  # đầy đủ
    (b'th.ng tin', b'th\xc3\xb4ng tin'),  # thông tin
    (b'b.t bu.c', b'b\xe1\xba\xafc bu\xe1\xbb\x99c'),  # bắt buộc
    (b'ph.i', b'ph\xe1\xba\xa3i'),  # phải
    (b't nh.t', b't\xc3\xad nh\xe1\xba\xa5t'),  # ít nhất
    (b'k. t.', b'k\xc3\xbd t\xe1\xbb\xb1'),  # ký tự
]

# Thực hiện thay thế
for old, new in replacements_bytes:
    raw = raw.replace(old, new)

# Ghi lại file
with open('main.py', 'wb') as f:
    f.write(raw)

print('Fixed Vietnamese encoding with byte-level replacement')
