# Báo cáo tích hợp DAT Tây Đô

Ngày audit/triển khai local: 29/11/2026

## 1. Kiến trúc trước và sau

Trước thay đổi, `streamlit_app.py` xác thực bằng MongoDB rồi gọi trực tiếp `render_user_search_ui()` cho engine DAT Cần Thơ port 55. Sau thay đổi, entry point gọi `render_center_search_ui()`; router chỉ hiển thị trung tâm mà User được cấp quyền. DAT Cần Thơ vẫn gọi `core.dat_lookup` và `dat_engine_pro` hiện tại. DAT Tây Đô dùng package mới `core/dat_tay_do` với HTTP Session, cookie, cache và trạng thái riêng.

## 2. Kết nối DAT Tây Đô

Client đọc cấu hình từ biến môi trường, GET trang đăng nhập, phát hiện form HTML, POST đúng field động, sau đó đọc danh sách khóa học và kết quả bằng BeautifulSoup. Không có thao tác thêm/sửa/xóa dữ liệu nguồn. Mật khẩu không nằm trong mã nguồn, frontend hoặc log.

Endpoint port 68 hiện trả HTTP và redirect `/phienhoc.php` tới `/index.php`; form công khai dùng `txtTaiKhoan`, `txtMatKhau`, `txtSubmit`. HTTPS trên cùng port không bắt tay thành công trong audit. Vì vậy client mặc định chặn HTTP và chỉ cho phép preview khi có `DAT_TAYDO_ALLOW_INSECURE_HTTP=true`.

## 3. Endpoint đã xác minh

- PASS: `http://dat.taydo.store:68/phienhoc.php` bằng GET chỉ đọc, HTTP 200.
- PASS: redirect cuối tới `/index.php` và nhận form đăng nhập.
- PASS: nhận diện field `txtTaiKhoan`, `txtMatKhau`, `txtSubmit`.
- FAIL/CHƯA XÁC MINH: đăng nhập và tra cứu dữ liệu thật vì môi trường hiện tại chưa có `DAT_TAYDO_PASSWORD`.
- FAIL/CHƯA DÙNG: HTTPS trên port 68 không bắt tay thành công.

## 4. File mới

- `.env.example`
- `DAT_TAY_DO_SETUP.md`
- `DAT_TAY_DO_REPORT.md`
- `core/center_router.py`
- `core/dat_permissions.py`
- `core/dat_tay_do/__init__.py`
- `core/dat_tay_do/client.py`
- `core/dat_tay_do/config.py`
- `core/dat_tay_do/errors.py`
- `core/dat_tay_do/lookup.py`
- `core/dat_tay_do/parser.py`
- `core/dat_tay_do/ui.py`
- `test_dat_tay_do.py`

## 5. File hiện tại chỉnh sửa

- `streamlit_app.py`: thay điểm gọi UI User bằng center router; xóa trạng thái tra cứu khi logout hoặc đổi User.
- `core/mongodb_manager.py`: thêm đọc quyền tương thích ngược, cập nhật nested permission bằng `$set` và quyền mặc định cho User đăng ký mới.
- `HV/admin_ui.py`: thêm checkbox cấp/thu hồi quyền Cần Thơ/Tây Đô và nút mở tra cứu dành cho Admin.

Không chỉnh sửa engine DAT Cần Thơ, `core/dat_lookup.py`, `dat_engine.py` hoặc `dat_engine_pro.py`.

## 6. MongoDB

Không migration và không ghi đè document. User cũ không có `dat_permissions` được hiểu là `can_tho=true`, `tay_do=false`. User mới có:

```json
{"dat_permissions": {"can_tho": true, "tay_do": false}}
```

Admin cập nhật bằng các key `dat_permissions.can_tho` và `dat_permissions.tay_do`; các trường password, CCCD, role, device ID, hạn dùng và cache Cần Thơ không bị ghi đè.

## 7. RBAC và data isolation

Router kiểm tra quyền mới nhất từ MongoDB trước khi hiển thị trung tâm. Business service kiểm tra trước và sau mỗi operation; quyền bị thu hồi trong lúc request thì không trả kết quả. Feature flag tắt sẽ không gọi port 68. Tây Đô có `requests.Session`, cache, kết quả và session state riêng; kết quả có `_center_id=tay_do` và `_request_id`.

## 8. Kiểm thử

- PASS: `test_dat_tay_do.py` và `test_dedup.py` trong virtualenv với dependency dự án: 9 passed.
- PASS: `compileall` toàn bộ module liên quan.
- PASS: import `streamlit_app` bằng Streamlit 1.40.0.
- PASS: parser form, khóa học, metric, cache mock, permission deny/allow, re-check quyền sau response, feature flag không request.
- PASS: GET audit endpoint công khai.
- CHƯA PASS/CHƯA XÁC MINH: login/lookup DAT Tây Đô với dữ liệu thật; full regression UI + MongoDB thật; Admin cấp quyền trên database thật; timeout thực tế của port 68.

## 9. Hiệu năng

Đã kiểm tra cache/session bằng mock, không stress server thật. Chưa báo cáo mục tiêu 1–5 giây hoặc dưới 500 ms vì chưa có password môi trường và chưa được phép chạy tra cứu dữ liệu thật. Không có thay đổi vào cache/engine Cần Thơ.

## 10. Chạy local/preview

1. Sao chép `.env.example` thành `.env` hoặc cấu hình biến môi trường ngoài Git.
2. Đặt `ENABLE_DAT_TAY_DO=false` để chạy chế độ an toàn cũ.
3. Chỉ sau khi có proxy HTTPS hoặc chấp nhận rủi ro preview mới đặt `ENABLE_DAT_TAY_DO=true` và `DAT_TAYDO_ALLOW_INSECURE_HTTP=true`.
4. Cấu hình `DAT_TAYDO_PASSWORD` từ secret manager/environment, không ghi vào file commit.
5. Chạy `streamlit run streamlit_app.py`.

## 11. Rollback

Đặt `ENABLE_DAT_TAY_DO=false` và restart app; quyền MongoDB không bị xóa. Nếu cần hoàn nguyên code, chỉ revert các file nêu ở mục 4–5; không rollback hoặc xóa collection `users`.

## 12. Git/Production

Chưa commit, chưa deploy Production và chưa tạo Preview URL. Ba file `.pyc` tracked đã modified từ trước audit vẫn được giữ nguyên, không ghi đè. Checkpoint audit nằm tại `scratch/audit_20261129_231145`.
