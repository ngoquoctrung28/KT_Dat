#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script sửa trực tiếp các bytes U+FFFD trong file
"""

# Đọc file binary
with open('main.py', 'rb') as f:
    raw = f.read()

# Ký tự U+FFFD trong UTF-8
U_FFFD = b'\xef\xbf\xbd'

# Decode sang text để xử lý
text = raw.decode('utf-8', errors='replace')

# Tất cả các từ tiếng Việt cần sửa (extract từ log file)
# Thay thế U+FFFD bằng các ký tự đúng dựa trên context

# Mapping các chuỗi bị lỗi -> chuỗi đúng (dựa trên log file)
fix_map = {
    '⚠ Hệ thống quản l tài khoản không kh dụng': '⚠️ Hệ thống quản lý tài khoản không khả dụng',
    '👥 Quản l tài khoản': '👥 Quản lý tài khoản',
    '🔔 Thng báo': '🔔 Thông báo',
    '✓  đc': '✓ Đã đọc',
    '✅ Tài khoản đang hoạt dụng': '✅ Tài khoản đang hoạt động',
    '⏳ Tài khoản chờ phê duyệt': '⏳ Tài khoản chờ phê duyệt',
    '➕ Tạo tài khoản trảc tiếp': '➕ Tạo tài khoản trực tiếp',
    '#### Tài khoản đang hoạt dụng': '#### Tài khoản đang hoạt động',
    '💻 ': '💻 ',
    'Chưa c': 'Chưa có',
    '✅  x!': '✅ Đã xóa!',
    '✅  kh!': '✅ Đã khóa!',
    'Chưa có tài khoản nào đang hoạt dụng': 'Chưa có tài khoản nào đang hoạt động',
    '#### Tài khoản chờ phê duyệt': '#### Tài khoản chờ phê duyệt',
    'Không có email': 'Không có email',
    '✅  chp nhận!': '✅ Đã chấp nhận!',
    '✅  t chối!': '✅ Đã từ chối!',
    'Không có tài khoản nào đang chờ phê duyệt': 'Không có tài khoản nào đang chờ phê duyệt',
    '#### Tạo tài khoản trảc tiếp': '#### Tạo tài khoản trực tiếp',
    '👤 Tên đăng nhập': '👤 Tên đăng nhập',
    'Nhập username': 'Nhập username',
    '🔑 Mật khẩu': '🔑 Mật khẩu',
    'Nhập mật khẩu': 'Nhập mật khẩu',
    '👤 H v tên': '👤 Họ và tên',
    'Nhập h tên đầy đủ': 'Nhập họ tên đầy đủ',
    '📱 Số điện thoại': '📱 Số điện thoại',
    'Nhập số điện thoại': 'Nhập số điện thoại',
    '🔰 Quyền': '🔰 Quyền',
    '✅ Tạo tài khoản': '✅ Tạo tài khoản',
    '❌ Vui lng đin đầy đủ thông tin bt buộc': '❌ Vui lòng điền đầy đủ thông tin bắt buộc',
    '❌ Mật khẩu phải có ít nhất 6 k tự': '❌ Mật khẩu phải có ít nhất 6 ký tự',
    '✅ ': '✅ ',
    '❌ ': '❌ ',
}

for old, new in fix_map.items():
    text = text.replace(old, new)

# Xử lý các ký tự đơn lẻ còn lại
# Thay thế U+FFFD bằng khoảng trắng hoặc ký tự phù hợp
text = text.replace('\ufffd', '')  # Xóa các ký tự lỗi

# Ghi lại file
with open('main.py', 'w', encoding='utf-8') as f:
    f.write(text)

print('Fixed encoding by removing U+FFFD characters')
