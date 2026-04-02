# 📊 Ứng dụng Tổng hợp & Tra cứu Excel

Ứng dụng Streamlit để tự động tổng hợp, tra cứu và xuất báo cáo từ nhiều file Excel khác nhau.

## ✨ Tính năng

- **📁 Quản lý File Excel**: Upload và quản lý nhiều file Excel cùng lúc
- **🔄 Tổng hợp Dữ liệu**: Tự động gộp dữ liệu từ nhiều file và sheet
- **🔍 Tra cứu Thông tin**: Tìm kiếm thông minh với nhiều tùy chọn (chứa, chính xác, bắt đầu, kết thúc)
- **📈 Thống kê & Phân tích**: Thống kê mô tả và biểu đồ trực quan
- **📤 Xuất Báo cáo**: Xuất dữ liệu ra Excel hoặc CSV

## 🚀 Cài đặt

1. **Cài đặt các thư viện cần thiết:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Chạy ứng dụng:**
   ```bash
   streamlit run app.py
   ```

3. **Mở trình duyệt:**
   Ứng dụng sẽ tự động mở tại `http://localhost:8501`

## 📖 Hướng dẫn sử dụng

### 1. Tải lên File Excel
- Ở sidebar bên trái, click "Chọn các file Excel"
- Chọn một hoặc nhiều file (.xlsx hoặc .xls)
- Click nút "📥 Tải lên & Xử lý"
- Các file đã tải sẽ hiển thị trong danh sách

### 2. Tổng hợp Dữ liệu
- Chuyển sang tab "📊 Tổng hợp"
- Click nút "🔄 Tổng hợp Tất cả"
- Dữ liệu từ tất cả các file và sheet sẽ được gộp lại
- Có thể lọc theo file nguồn hoặc sheet

### 3. Tra cứu Thông tin
- Chuyển sang tab "🔍 Tra cứu"
- Nhập từ khóa cần tìm
- Chọn kiểu tìm kiếm (chứa, chính xác, bắt đầu, kết thúc)
- Chọn các cột muốn tìm kiếm
- Click "🔍 Tìm kiếm"

### 4. Xem Thống kê
- Tab "📈 Thống kê" cung cấp:
  - Thống kê mô tả cho các cột số
  - Biểu đồ phân bố
  - Thống kê theo nhóm

### 5. Xuất Báo cáo
- Chuyển sang tab "� Xuất báo cáo"
- Chọn dữ liệu cần xuất (tất cả hoặc kết quả tra cứu)
- Chọn định dạng (Excel hoặc CSV)
- Nhập tên file
- Click "💾 Tải xuống"

## 🛠️ Công nghệ sử dụng

- **Streamlit**: Framework tạo ứng dụng web
- **Pandas**: Xử lý và phân tích dữ liệu
- **OpenPyXL**: Đọc/ghi file Excel
- **Plotly**: Tạo biểu đồ tương tác

## 📝 Lưu ý

- Hỗ trợ file Excel định dạng .xlsx và .xls
- Dữ liệu từ các file sẽ được thêm 2 cột: "Nguồn_File" và "Sheet" để theo dõi nguồn gốc
- Các file có cấu trúc khác nhau vẫn có thể tổng hợp được
- Tất cả dữ liệu được xử lý trong bộ nhớ, không lưu trên server

## 🤝 Đóng góp

Mọi góp ý và đóng góp đều được chào đón!

## 📄 License

MIT License
