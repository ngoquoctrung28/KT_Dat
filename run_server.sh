#!/bin/bash

echo "========================================"
echo "   KHOI DONG MAY CHU STREAMLIT"
echo "========================================"
echo ""
echo "Dang tim dia chi IP cua may tinh..."
echo ""

# Lấy địa chỉ IP của máy tính (Linux/Mac)
IP=$(hostname -I | awk '{print $1}')

# Nếu không tìm thấy, thử cách khác
if [ -z "$IP" ]; then
    IP=$(ip addr show | grep -oP 'inet \K[\d.]+' | grep -v '127.0.0.1' | head -1)
fi

echo "Dia chi IP noi bo (LAN): $IP"
echo ""
echo "========================================"
echo "   HUONG DAN TRUY CAP QUA TRINH DUYET"
echo "========================================"
echo ""
echo "1. TREN MAY CHU NAY:"
echo "   Mo Chrome va nhap: http://localhost:8501"
echo ""
echo "2. TREN MAY KHAC (cung mang LAN):"
echo "   Mo Chrome va nhap: http://$IP:8501"
echo ""
echo "3. TRUY CAP TU XA (qua Internet):"
echo "   - Can cau hinh port forwarding tren router"
echo "   - Su dung dia chi IP cong cong cua ban"
echo "   - Hoac su dung dich vu nhu ngrok"
echo ""
echo "========================================"
echo "   LINK TRUY CAP NHANH"
echo "========================================"
echo ""
echo "Tren may chu:     http://localhost:8501"
echo ""
echo "Tren may khac:    http://$IP:8501"
echo ""
echo "========================================"
echo ""
echo "Dang khoi dong Streamlit server..."
echo "Nhan Ctrl+C de dung server."
echo ""
echo "========================================"
echo ""

# Chạy Streamlit với host 0.0.0.0 để lắng nghe trên tất cả interface
streamlit run streamlit_app.py --server.address 0.0.0.0 --server.port 8501
