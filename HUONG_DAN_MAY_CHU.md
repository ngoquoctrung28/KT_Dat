# Hướng dẫn chạy máy chủ Streamlit và truy cập qua trình duyệt

## Cách chạy máy chủ

### Trên Windows:
1. Chạy file `run_server.bat` (double-click hoặc chạy từ Command Prompt)
2. File này sẽ tự động:
   - Tìm địa chỉ IP của máy tính
   - Hiển thị thông tin kết nối
   - Khởi động Streamlit server

### Trên Linux/Mac:
1. Mở Terminal
2. Chạy lệnh:
   ```bash
   chmod +x run_server.sh
   ./run_server.sh
   ```

## Cách truy cập qua trình duyệt Chrome

### 1. Trên máy chủ (máy đang chạy server):
- Mở **Google Chrome**
- Nhập vào thanh địa chỉ: `http://localhost:8501`
- Nhấn Enter
- Ứng dụng sẽ hiển thị

### 2. Từ máy tính khác trong cùng mạng LAN:
- Mở **Google Chrome** trên máy tính khác
- Nhập vào thanh địa chỉ: `http://[ĐỊA_CHỈ_IP_MÁY_CHỦ]:8501`
  - Ví dụ: `http://192.168.1.100:8501`
- Nhấn Enter
- Ứng dụng sẽ hiển thị

### 3. Tìm địa chỉ IP của máy chủ:
- **Trên Windows:** Chạy `ipconfig` trong Command Prompt, tìm "IPv4 Address"
- **Trên Linux/Mac:** Chạy `ifconfig` hoặc `ip addr show`
- Hoặc xem trong cửa sổ khi chạy `run_server.bat` hoặc `run_server.sh`

## Lưu ý quan trọng

### Firewall:
- **Windows:** Cần cho phép Streamlit qua Windows Firewall
  - Vào Windows Defender Firewall → Allow an app
  - Tìm Python hoặc Streamlit và cho phép qua Firewall
  - Hoặc cho phép port 8501

- **Linux:** Cần mở port 8501
  ```bash
  sudo ufw allow 8501
  ```

### Mạng:
- Đảm bảo các máy tính đều trong cùng một mạng LAN
- Máy chủ và máy con phải kết nối cùng router/mạng

### Bảo mật:
- ⚠️ **Cảnh báo:** Ứng dụng này chạy trên mạng nội bộ, không có xác thực
- Chỉ sử dụng trong mạng nội bộ an toàn
- Không expose ra Internet nếu không có bảo mật

## Cách chạy thủ công (nếu script không hoạt động)

### Windows:
```cmd
streamlit run app.py --server.address 0.0.0.0 --server.port 8501
```

### Linux/Mac:
```bash
streamlit run app.py --server.address 0.0.0.0 --server.port 8501
```

## Kiểm tra kết nối

1. **Trên máy chủ:**
   - Mở Chrome, nhập: `http://localhost:8501`
   - Nếu ứng dụng hiển thị → Server hoạt động tốt

2. **Từ máy khác (LAN):**
   - Mở Chrome, nhập: `http://[IP_MÁY_CHỦ]:8501`
   - Ví dụ: `http://192.168.1.100:8501`
   - Nếu ứng dụng hiển thị → Kết nối thành công

3. **Nếu không kết nối được:**
   - Kiểm tra Firewall đã mở port 8501 chưa
   - Kiểm tra địa chỉ IP có đúng không
   - Thử ping từ máy con: `ping [IP_MÁY_CHỦ]`

## Xử lý sự cố

### Không kết nối được từ máy khác:
1. Kiểm tra Firewall đã mở port 8501 chưa
2. Kiểm tra địa chỉ IP có đúng không
3. Kiểm tra cả hai máy đều trong cùng mạng
4. Thử ping từ máy con đến máy chủ: `ping [IP_MÁY_CHỦ]`

### Port đã được sử dụng:
- Thay đổi port trong script: `--server.port 8502` (hoặc port khác)
- Hoặc dừng ứng dụng đang chạy trên port đó

## Tắt máy chủ

- Nhấn `Ctrl+C` trong cửa sổ Terminal/Command Prompt đang chạy server
