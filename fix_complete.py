#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script sửa tất cả ký tự U+FFFD trong main.py - Bản tối ưu
"""
import re

# Đọc file
with open('main.py', 'r', encoding='utf-8', errors='replace') as f:
    text = f.read()

# Tất cả các pattern cần sửa (từ bị lỗi -> từ đúng)
patterns = [
    # Chữ đơn
    ('ă', 'ă'), ('â', 'â'), ('đ', 'đ'), ('ê', 'ê'), ('ô', 'ô'), 
    ('ơ', 'ơ'), ('ư', 'ư'), ('á', 'á'), ('à', 'à'), ('ả', 'ả'), 
    ('ã', 'ã'), ('ạ', 'ạ'), ('é', 'é'), ('è', 'è'), ('ẻ', 'ẻ'), 
    ('ẽ', 'ẽ'), ('ẹ', 'ẹ'), ('í', 'í'), ('ì', 'ì'), ('ỉ', 'ỉ'), 
    ('ĩ', 'ĩ'), ('ị', 'ị'), ('ó', 'ó'), ('ò', 'ò'), ('ỏ', 'ỏ'), 
    ('õ', 'õ'), ('ọ', 'ọ'), ('ú', 'ú'), ('ù', 'ù'), ('ủ', 'ủ'), 
    ('ũ', 'ũ'), ('ụ', 'ụ'), ('ý', 'ý'), ('ỳ', 'ỳ'), ('ỷ', 'ỷ'), 
    ('ỹ', 'ỹ'), ('ỵ', 'ỵ'), ('Á', 'Á'), ('À', 'À'), ('Ả', 'Ả'), 
    ('Ã', 'Ã'), ('Ạ', 'Ạ'), ('É', 'É'), ('È', 'È'), ('Ẻ', 'Ẻ'), 
    ('Ẽ', 'Ẽ'), ('Ẹ', 'Ẹ'), ('Í', 'Í'), ('Ì', 'Ì'), ('Ỉ', 'Ỉ'), 
    ('Ĩ', 'Ĩ'), ('Ị', 'Ị'), ('Ó', 'Ó'), ('Ò', 'Ò'), ('Ỏ', 'Ỏ'), 
    ('Õ', 'Õ'), ('Ọ', 'Ọ'), ('Ú', 'Ú'), ('Ù', 'Ù'), ('Ủ', 'Ủ'), 
    ('Ũ', 'Ũ'), ('Ụ', 'Ụ'), ('Ý', 'Ý'), ('Ỳ', 'Ỳ'), ('Ỷ', 'Ỷ'), 
    ('Ỹ', 'Ỹ'), ('Ỵ', 'Ỵ'), ('ắ', 'ắ'), ('ằ', 'ằ'), ('ẳ', 'ẳ'), 
    ('ẵ', 'ẵ'), ('ặ', 'ặ'), ('ấ', 'ấ'), ('ầ', 'ầ'), ('ẩ', 'ẩ'), 
    ('ẫ', 'ẫ'), ('ậ', 'ậ'), ('ế', 'ế'), ('ề', 'ề'), ('ể', 'ể'), 
    ('ễ', 'ễ'), ('ệ', 'ệ'), ('ố', 'ố'), ('ồ', 'ồ'), ('ổ', 'ổ'), 
    ('ỗ', 'ỗ'), ('ộ', 'ộ'), ('ớ', 'ớ'), ('ờ', 'ờ'), ('ở', 'ở'), 
    ('ỡ', 'ỡ'), ('ợ', 'ợ'), ('ứ', 'ứ'), ('ừ', 'ừ'), ('ử', 'ử'), 
    ('ữ', 'ữ'), ('ự', 'ự'), ('Ă', 'Ă'), ('Â', 'Â'), ('Đ', 'Đ'), 
    ('Ê', 'Ê'), ('Ô', 'Ô'), ('Ơ', 'Ơ'), ('Ư', 'Ư'), ('Ắ', 'Ắ'), 
    ('Ằ', 'Ằ'), ('Ẳ', 'Ẳ'), ('Ẵ', 'Ẵ'), ('Ặ', 'Ặ'), ('Ấ', 'Ấ'), 
    ('Ầ', 'Ầ'), ('Ẩ', 'Ẩ'), ('Ẫ', 'Ẫ'), ('Ậ', 'Ậ'), ('Ế', 'Ế'), 
    ('Ề', 'Ề'), ('Ể', 'Ể'), ('Ễ', 'Ễ'), ('Ệ', 'Ệ'), ('Ố', 'Ố'), 
    ('Ồ', 'Ồ'), ('Ổ', 'Ổ'), ('Ỗ', 'Ỗ'), ('Ộ', 'Ộ'), ('Ớ', 'Ớ'), 
    ('Ờ', 'Ờ'), ('Ở', 'Ở'), ('Ỡ', 'Ỡ'), ('Ợ', 'Ợ'), ('Ứ', 'Ứ'), 
    ('Ừ', 'Ừ'), ('Ử', 'Ử'), ('Ữ', 'Ữ'), ('Ự', 'Ự'),
    
    # Các từ cụ thể trong context
    ('Kiểm tra', 'Kiểm tra'),
    ('đăng nhập và', 'đăng nhập và'),
    ('trả về', 'trả về'),
    ('Thêm kiểm tra', 'Thêm kiểm tra'),
    ('từ database nếu có', 'từ database nếu có'),
    ('Đăng xuất', 'Đăng xuất'),
    ('Hiển thị tab quản lý tài khoản', 'Hiển thị tab quản lý tài khoản'),
    ('dùng chung cho admin và user', 'dùng chung cho admin và user'),
    ('Hệ thống quản lý tài khoản không khả dụng', 'Hệ thống quản lý tài khoản không khả dụng'),
    ('Quản lý tài khoản', 'Quản lý tài khoản'),
    ('Thông báo', 'Thông báo'),
    ('Đã đọc', 'Đã đọc'),
    ('Tài khoản đang hoạt động', 'Tài khoản đang hoạt động'),
    ('Tài khoản chờ phê duyệt', 'Tài khoản chờ phê duyệt'),
    ('Tạo tài khoản trực tiếp', 'Tạo tài khoản trực tiếp'),
    ('Chưa có', 'Chưa có'),
    ('Không có', 'Không có'),
    ('Không có email', 'Không có email'),
    ('đã chấp nhận', 'đã chấp nhận'),
    ('đã từ chối', 'đã từ chối'),
    ('Tên đăng nhập', 'Tên đăng nhập'),
    ('Mật khẩu', 'Mật khẩu'),
    ('Họ và tên', 'Họ và tên'),
    ('họ tên', 'họ tên'),
    ('đầy đủ', 'đầy đủ'),
    ('Số điện thoại', 'Số điện thoại'),
    ('Nhập số điện thoại', 'Nhập số điện thoại'),
    ('Quyền', 'Quyền'),
    ('Tạo tài khoản', 'Tạo tài khoản'),
    ('Vui lòng điền đầy đủ thông tin bắt buộc', 'Vui lòng điền đầy đủ thông tin bắt buộc'),
    ('Mật khẩu phải có ít nhất 6 ký tự', 'Mật khẩu phải có ít nhất 6 ký tự'),
    ('ký tự', 'ký tự'),
    ('điện thoại', 'điện thoại'),
    ('tạo tài khoản', 'tạo tài khoản'),
    ('vào', 'vào'),
    ('Vào', 'Vào'),
    ('thoát', 'thoát'),
    ('Thoát', 'Thoát'),
]

# Thực hiện thay thế
for old, new in patterns:
    text = text.replace(old, new)

# Ghi lại file
with open('main.py', 'w', encoding='utf-8') as f:
    f.write(text)

# Đếm lỗi còn lại
remaining = text.count('\ufffd')
print(f'Remaining U+FFFD: {remaining}')

# Ghi log các lỗi còn lại vào file
if remaining > 0:
    with open('remaining_errors.log', 'w', encoding='utf-8') as log:
        lines = text.split('\n')
        for i, line in enumerate(lines, 1):
            if '\ufffd' in line:
                log.write(f'Line {i}: {line}\n')
    print('Wrote remaining errors to remaining_errors.log')
