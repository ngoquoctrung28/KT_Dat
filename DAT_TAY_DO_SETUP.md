# DAT Tây Đô Add-on

## Phạm vi

Add-on này chỉ đọc dữ liệu từ DAT Tây Đô port 68. DAT Cần Thơ port 55 tiếp tục dùng engine hiện tại, session hiện tại và cache hiện tại.

## Cấu hình local/preview

Đặt các biến môi trường sau trước khi chạy Streamlit:

```env
ENABLE_DAT_TAY_DO=false
DAT_TAYDO_BASE_URL=http://dat.taydo.store:68
DAT_TAYDO_LOGIN_PATH=/phienhoc.php
DAT_TAYDO_USERNAME=minhthu
DAT_TAYDO_PASSWORD=<mật khẩu được cấp riêng>
DAT_TAYDO_ALLOW_INSECURE_HTTP=false
```

Không ghi mật khẩu vào Git, frontend, log hoặc file `.env.example`.

Endpoint port 68 hiện chỉ phản hồi HTTP; HTTPS trên cùng cổng chưa bắt tay thành công trong audit. Vì vậy, không bật `DAT_TAYDO_ALLOW_INSECURE_HTTP` trên môi trường thật. Chỉ dùng cờ này cho preview nội bộ sau khi chấp nhận rủi ro hoặc đặt một proxy HTTPS ở phía trước.

`ENABLE_DAT_TAY_DO=false` là mặc định an toàn. Khi tắt flag, website không gọi port 68 và DAT Cần Thơ tiếp tục chạy theo luồng cũ.

## Quyền truy cập

User cũ chưa có `dat_permissions` được giữ quyền Cần Thơ và mặc định không có quyền Tây Đô. Admin cấp hoặc thu hồi hai quyền trong tab quản lý thành viên. Quyền được lưu bằng các trường lồng nhau:

```json
{
  "dat_permissions.can_tho": true,
  "dat_permissions.tay_do": false
}
```

Admin luôn có quyền cả hai trung tâm. Mỗi session DAT Tây Đô dùng một `requests.Session` riêng; không dùng cookie hoặc cache của DAT Cần Thơ.

## Rollback

Đặt `ENABLE_DAT_TAY_DO=false` rồi khởi động lại app. Việc này không xóa quyền đã cấp và không cần rollback database. Nếu cần hoàn nguyên mã nguồn, dùng checkpoint trong `scratch/audit_20261129_231145` và chỉ phục hồi các file của add-on cùng các điểm nối.

## Giới hạn xác minh

Endpoint hiện công khai redirect từ `/phienhoc.php` tới `/index.php` và trả form POST đăng nhập. Chưa thực hiện đăng nhập hoặc tra cứu dữ liệu thật khi `DAT_TAYDO_PASSWORD` chưa được cấu hình trong môi trường chạy. Cần xác minh lại form tra cứu sau khi có biến môi trường trong môi trường preview, không đưa mật khẩu vào commit.
