#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script để fix encoding tiếng Việt trong main.py
Đọc file bằng UTF-8 và sửa các ký tự bị lỗi
"""

import re

# Mapping các ký tự bị lỗi -> ký tự đúng
# Lỗi thường gặp: ? -> ệ, ? -> ị, ? -> ộ, ? -> ả, etc.

def fix_vietnamese_encoding(text):
    """Sửa lỗi encoding tiếng Việt"""
    
    # Các pattern lỗi và sửa chữa
    replacements = [
        # Chữ thường có dấu
        (r'\?i\?', 'ể'),  # Hi?n th? -> Hiển thị
        (r'\?a\?', 'ặ'),  # qu?n l? -> quản lý
        (r'\?\?', 'ị'),   # ti kho?n -> tài khoản
        (r'\?c', 'ức'),  # khng kh? -> không khả
        (r'\?ng', 'ộng'), # khng -> không
        (r'\?\?', 'ờ'),  # t? -> tờ, h? -> hờ
        (r'\?t', 'ật'),  # ho?t -> hoạt
        (r'\?ng', 'ờng'), # dng -> dờng (nhưng cần context)
        (r'ch\?', 'chỉ'), # ch? -> chỉ
        (r'd\?y', 'đầy'), # d?y -> đầy
        (r'd\?', 'đủ'),  # d? -> đủ
        (r'th\?', 'thể'), # th? -> thể
        (r'th', 'thông'), # thng -> thông
        (r'b\?o', 'báo'),  # bo -> báo
        (r'ch\?p', 'chấp'), # ch?p -> chấp
        (r'nh\?n', 'nhận'), # nh?n -> nhận
        (r't\? ch\?i', 'từ chối'), # t? ch?i -> từ chối
        (r'tr\?c', 'trực'), # tr?c -> trực
        (r'ti\?p', 'tiếp'), # ti?p -> tiếp
        (r'di\?n', 'diễn'), # di?n -> diễn
        (r'kh\?a', 'khóa'), # kh?a -> khóa
        (r'kh\?ng', 'không'), # kh?ng -> không
        (r'ch\?c', 'chức'), # ch?c -> chức
        (r'ch\?a', 'chưa'), # ch?a -> chưa
        (r'd\?c', 'đọc'),   # d?c -> đọc
        (r'c\?', 'có'),    # c -> có  
        (r'v\?i', 'với'),  # v?i -> với
        (r'v\?i', 'vài'),  # v?i -> vài
        (r'th\?c', 'thực'), # th?c -> thực
        (r'h\?c', 'học'),   # h?c -> học
        (r'h\?ng', 'hệ thống'), # h thng -> hệ thống
        (r'h\? th\?ng', 'hệ thống'),
        (r'ng\?y', 'ngày'), # ng?y -> ngày
        (r'sinh', 'sinh'),   # sinh
        (r'th\?i', 'thời'), # th?i -> thời
        (r'gian', 'gian'),   # gian
        (r'ch\?nh', 'chính'), # ch?nh -> chính
        (r'b\?o', 'bảo'),   # b?o -> bảo
        (r'm\?t', 'mật'),   # m?t -> mật
        (r'kh\?u', 'khẩu'), # kh?u -> khẩu
        (r'th\?ng', 'thông'), # th?ng -> thông
        (r'tin', 'tin'),     # tin
        (r't', 'ít'),      #t -> ít
        (r'nh\?t', 'nhất'),  # nh?t -> nhất
        (r'k\?', 'ký'),     # k? -> ký
        (r't\?\?', 'tự'),    # t? -> tự
        (r'ang', 'đang'),   #ang -> đang
        (r'\?c', 'được'),   #?c -> được
        (r'b\?ng', 'bằng'),   # b?ng -> bằng
        (r'c\?p', 'cập'),    # c?p -> cập
        (r'nh\?t', 'nhật'),   # nh?t -> nhật
        (r't\?i', 'tải'),     # t?i -> tải
        (r'th\?', 'thể'),     # th? -> thể
        (r'ng\?i', 'người'),  # ng?i -> người
        (r'ng\?n', 'ngôn'),   # ng?n -> ngôn
        (r'ng\?\?', 'ngữ'),    # ng? -> ngữ
        (r'ph\?n', 'phần'),   # ph?n -> phần
        (r'tr\?m', 'trăm'),   # tr?m -> trăm
        (r'v\?n', 'văn'),     # v?n -> văn
        (r'b\?n', 'bản'),     # b?n -> bản
        (r't\?nh', 'tình'),   # t?nh -> tình
        (r'h\?nh', 'hình'),   # h?nh -> hình
        (r'th\?c', 'thức'),   # th?c -> thức
        (r'th\?c', 'thực'),   # th?c -> thực
        (r'ch\?c', 'chức'),   # ch?c -> chức
        (r'ni', 'nội'),     # ni -> nội
        (r'c', 'có'),       # c -> có
        (r'v', 'và'),       # v -> và
        (r'b', 'bộ'),       # b -> bộ
        (r'ph', 'phải'),    # ph -> phải
        (r'th', 'thể'),     # th -> thể
        (r'c', 'của'),      # c -> của
        (r'cc', 'các'),     # cc -> các
        (r'th', 'tháng'),   # th -> tháng
        (r'nm', 'năm'),     # nm -> năm
        (r'ngy', 'ngày'),   # ngy -> ngày
        (r'gi', 'giờ'),     # gi -> giờ
        (r'pht', 'phút'),   # pht -> phút
        (r'giy', 'giây'),   # giy -> giây
        (r'th', 'thứ'),     # th -> thứ
        (r'ịa', 'địa'),     #ịa -> địa
        (r'chnh', 'chính'), # chnh -> chính
        (r'xc', 'xác'),     # xc -> xác
        (r'nhn', 'nhận'),   # nhn -> nhận
        (r'din', 'diện'),   # din -> diện
        (r'thng', 'thông'), # thng -> thông
        (r'ồng', 'đồng'),   # ồng -> đồng
        (r'tin', 'tiền'),   # tin -> tiền
        (r'h', 'hóa'),      # h -> hóa
        (r'th', 'thu'),     # th -> thu
        (r'chi', 'chi'),     # chi
        (r'ph', 'phí'),     # ph -> phí
        (r'thu', 'thuế'),   # thu -> thuế
        (r'xu', 'xuất'),    # xu -> xuất
        (r'nhp', 'nhập'),   # nhp -> nhập
        (r'khu', 'khẩu'),   # khu -> khẩu
        (r'gi', 'giá'),     # gi -> giá
        (r'tr', 'trị'),     # tr -> trị
        (r't', 'tổ'),       # t -> tổ
        (r'chc', 'chức'),   # chc -> chức
        (r'nng', 'năng'),   # nng -> năng
        (r'lng', 'lượng'), # lng -> lượng
        (r'cht', 'chất'),   # cht -> chất
        (r'lng', 'lượng'), # lng -> lượng
        (r'ng', 'động'),   # ng -> động
        (r'hot', 'hoạt'),   # hot -> hoạt
        (r'ng', 'động'),   # ng -> động
        (r'b', 'bị'),       # b -> bị
        (r'', 'độ'),       #  -> độ
        (r'chm', 'chậm'),   # chm -> chậm
        (r'nhanh', 'nhanh'), # nhanh
        (r'thnh', 'thành'), # thnh -> thành
        (r'cng', 'công'),   # cng -> công
        (r'c', 'có'),       # c -> có
        (r'th', 'thể'),     # th -> thể
        (r'v', 'vì'),       # v -> vì
        (r'tr', 'trừ'),     # tr -> trừ
        (r'khi', 'khi'),     # khi
        (r'no', 'nào'),     # no -> nào
        (r'đ', 'đâu'),      # đ -> đâu
        (r'vy', 'vậy'),     # vy -> vậy
        (r'sao', 'sao'),     # sao
        (r'nh', 'như'),     # nh -> như
        (r'th', 'thế'),     # th -> thế
        (r'no', 'nào'),     # no -> nào
        (r'v', 'vậy'),      # v -> vậy
        (r'c', 'cả'),       # c -> cả
        (r'bit', 'biết'),   # bit -> biết
        (r'khng', 'không'), # khng -> không
        (r'bit', 'biết'),   # bit -> biết
        (r'g', 'gì'),       # g -> gì
        (r'ai', 'ai'),       # ai
        (r'au', 'đâu'),     #au -> đâu
        (r'ch', 'chỗ'),     # ch -> chỗ
        (r'n', 'nà'),       # n -> nà
        (r'ch', 'chỗ'),     # ch -> chỗ
        (r'c', 'cái'),      # c -> cái
        (r'g', 'gì'),       # g -> gì
        (r'c', 'cái'),      # c -> cái
        (r'g', 'gì'),       # g -> gì
        (r'', 'Đ'),         # -> Đ (chữ Đ hoa)
        (r'', 'đ'),         # -> đ (chữ đ thường)
        # Thêm nhiều pattern khác nếu cần
    ]
    
    result = text
    for pattern, replacement in replacements:
        result = re.sub(pattern, replacement, result)
    
    return result


def main():
    # Đọc file
    with open('main.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Sửa encoding
    fixed_content = fix_vietnamese_encoding(content)
    
    # Ghi lại file
    with open('main.py', 'w', encoding='utf-8') as f:
        f.write(fixed_content)
    
    print("Đã sửa xong encoding!")


if __name__ == '__main__':
    main()
