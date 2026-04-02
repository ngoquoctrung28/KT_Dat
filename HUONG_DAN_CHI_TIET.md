# Hướng dẫn chi tiết - Từ đầu đến khi truy cập qua trình duyệt

## BƯỚC 1: Kiểm tra cài đặt Python và Streamlit

### 1.1. Kiểm tra Python đã cài đặt chưa:
- Mở **Command Prompt** (Windows) hoặc **Terminal** (Mac/Linux)
- Nhập lệnh: `python --version`
- Nếu hiển thị phiên bản (ví dụ: Python 3.9.0) → Đã cài đặt ✅
- Nếu báo lỗi → Cần cài đặt Python từ https://www.python.org/downloads/

### 1.2. Kiểm tra Streamlit đã cài đặt chưa:
- Trong Command Prompt/Terminal, nhập: `streamlit --version`
- Nếu hiển thị phiên bản → Đã cài đặt ✅
- Nếu báo lỗi → Cài đặt Streamlit:
  ```bash
  pip install streamlit
  ```

### 1.3. Cài đặt các thư viện cần thiết:
- Trong Command Prompt/Terminal, di chuyển đến thư mục chứa file `app.py`
- Nhập lệnh:
  ```bash
  pip install pandas openpyxl xlsxwriter plotly
  ```

---

## BƯỚC 2: Mở Firewall (QUAN TRỌNG!)

### 2.1. Trên Windows:

#### Cách 1: Cho phép qua Windows Firewall
1. Nhấn phím **Windows** + **R**
2. Nhập: `firewall.cpl` và nhấn Enter
3. Click **"Allow an app or feature through Windows Defender Firewall"** (hoặc "Cho phép ứng dụng qua tường lửa")
4. Click **"Change settings"** (hoặc "Thay đổi cài đặt")
5. Tìm và tick vào **"Python"** hoặc **"Streamlit"**
6. Đảm bảo cả **Private** và **Public** đều được tick
7. Click **OK**

#### Cách 2: Mở port 8501 thủ công
1. Nhấn phím **Windows** + **R**
2. Nhập: `wf.msc` và nhấn Enter
3. Click **"Inbound Rules"** (Quy tắc đến)
4. Click **"New Rule..."** (Quy tắc mới)
5. Chọn **"Port"** → Click **Next**
6. Chọn **"TCP"** → Nhập **8501** vào "Specific local ports" → Click **Next**
7. Chọn **"Allow the connection"** → Click **Next**
8. Tick tất cả (Domain, Private, Public) → Click **Next**
9. Đặt tên: "Streamlit Port 8501" → Click **Finish**

### 2.2. Trên Linux/Mac:
```bash
sudo ufw allow 8501
```

---

## BƯỚC 3: Tìm địa chỉ IP của máy tính

### 3.1. Trên Windows:
1. Nhấn phím **Windows** + **R**
2. Nhập: `cmd` và nhấn Enter
3. Trong Command Prompt, nhập: `ipconfig`
4. Tìm dòng **"IPv4 Address"** (Địa chỉ IPv4)
5. Ghi lại địa chỉ IP (ví dụ: `192.168.1.100`)

### 3.2. Trên Mac:
1. Mở **Terminal**
2. Nhập: `ifconfig | grep "inet "`
3. Tìm địa chỉ IP (thường bắt đầu bằng 192.168 hoặc 10.0)
4. Ghi lại địa chỉ IP

### 3.3. Trên Linux:
1. Mở **Terminal**
2. Nhập: `hostname -I`
3. Ghi lại địa chỉ IP đầu tiên

---

## BƯỚC 4: Khởi động máy chủ Streamlit

### 4.1. Trên Windows:
1. Mở **File Explorer** (Windows Explorer)
2. Điều hướng đến thư mục chứa file `app.py` và `run_server.bat`
3. **Double-click** vào file `run_server.bat`
4. Cửa sổ Command Prompt sẽ mở ra
5. Đợi vài giây để server khởi động
6. Bạn sẽ thấy thông tin:
   - Địa chỉ IP của máy
   - Link truy cập: `http://localhost:8501` (trên máy chủ)
   - Link truy cập: `http://[ĐỊA_CHỈ_IP]:8501` (từ máy khác)

### 4.2. Trên Mac/Linux:
1. Mở **Terminal**
2. Di chuyển đến thư mục chứa file:
   ```bash
   cd /đường/dẫn/đến/thư/mục
   ```
3. Cho phép file chạy:
   ```bash
   chmod +x run_server.sh
   ```
4. Chạy file:
   ```bash
   ./run_server.sh
   ```
5. Đợi server khởi động và ghi lại thông tin hiển thị

### 4.3. Kiểm tra server đã chạy:
- Bạn sẽ thấy dòng: `You can now view your Streamlit app in your browser.`
- Nếu thấy dòng này → Server đã chạy thành công ✅

---

## BƯỚC 5: Truy cập từ máy chủ (localhost)

1. Mở **Google Chrome** (hoặc trình duyệt khác)
2. Trong thanh địa chỉ, nhập: `http://localhost:8501`
3. Nhấn **Enter**
4. Ứng dụng sẽ hiển thị → Thành công! ✅

---

## BƯỚC 6: Truy cập từ máy tính khác (qua mạng)

### 6.1. Đảm bảo cả hai máy cùng mạng:
- Cả hai máy phải kết nối cùng một router/WiFi
- Kiểm tra: Cả hai máy đều có thể ping được nhau

### 6.2. Trên máy tính khác (máy con):
1. Mở **Google Chrome**
2. Trong thanh địa chỉ, nhập: `http://[ĐỊA_CHỈ_IP_MÁY_CHỦ]:8501`
   - Ví dụ: `http://192.168.1.100:8501`
   - Thay `192.168.1.100` bằng địa chỉ IP thực tế của máy chủ
3. Nhấn **Enter**
4. Ứng dụng sẽ hiển thị → Thành công! ✅

### 6.3. Nếu không kết nối được:
- Kiểm tra lại địa chỉ IP có đúng không
- Kiểm tra Firewall đã mở port 8501 chưa
- Thử ping từ máy con: Mở Command Prompt, nhập `ping [ĐỊA_CHỈ_IP_MÁY_CHỦ]`
- Đảm bảo server vẫn đang chạy trên máy chủ

---

## BƯỚC 7: Tạo bookmark cho dễ truy cập

### 7.1. Trên máy chủ:
1. Trong Chrome, truy cập: `http://localhost:8501`
2. Nhấn **Ctrl + D** (hoặc click vào biểu tượng ngôi sao)
3. Đặt tên: "Ứng dụng Excel - Local"
4. Click **Done**

### 7.2. Trên máy con:
1. Trong Chrome, truy cập: `http://[ĐỊA_CHỈ_IP_MÁY_CHỦ]:8501`
2. Nhấn **Ctrl + D** (hoặc click vào biểu tượng ngôi sao)
3. Đặt tên: "Ứng dụng Excel - Server"
4. Click **Done**

---

## TÓM TẮT CÁC LINK QUAN TRỌNG

- **Trên máy chủ:** `http://localhost:8501`
- **Từ máy khác:** `http://[ĐỊA_CHỈ_IP]:8501`
  - Ví dụ: `http://192.168.1.100:8501`

---

## XỬ LÝ SỰ CỐ THƯỜNG GẶP

### Lỗi: "This site can't be reached"
**Nguyên nhân:** Firewall chưa mở port 8501
**Giải pháp:** Làm lại BƯỚC 2 (Mở Firewall)

### Lỗi: "Connection refused"
**Nguyên nhân:** Server chưa chạy hoặc địa chỉ IP sai
**Giải pháp:** 
- Kiểm tra server đang chạy trên máy chủ
- Kiểm tra lại địa chỉ IP

### Lỗi: "Port 8501 is already in use"
**Nguyên nhân:** Có ứng dụng khác đang dùng port 8501
**Giải pháp:**
- Tắt ứng dụng đang dùng port đó
- Hoặc đổi port trong `run_server.bat`: thay `8501` thành `8502`

### Không tìm thấy địa chỉ IP
**Giải pháp:**
- Đảm bảo máy tính đã kết nối mạng
- Thử lệnh: `ipconfig /all` (Windows) hoặc `ifconfig` (Mac/Linux)

---

## LƯU Ý QUAN TRỌNG

1. ⚠️ **Server phải luôn chạy:** Để máy khác truy cập được, cửa sổ Command Prompt/Terminal chạy server phải luôn mở
2. ⚠️ **Không tắt cửa sổ server:** Nếu đóng cửa sổ, server sẽ dừng và không ai truy cập được
3. ⚠️ **Bảo mật:** Ứng dụng này không có mật khẩu, chỉ dùng trong mạng nội bộ an toàn
4. ✅ **Lưu địa chỉ IP:** Ghi lại địa chỉ IP để dễ dàng truy cập sau này

---

## HỖ TRỢ

Nếu gặp vấn đề, kiểm tra:
1. Python và Streamlit đã cài đặt đúng chưa
2. Firewall đã mở port 8501 chưa
3. Địa chỉ IP có đúng không
4. Server có đang chạy không
5. Cả hai máy có cùng mạng không
