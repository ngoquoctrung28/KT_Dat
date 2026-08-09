@echo off
chcp 65001 >nul
title Khởi động DAT Failover Engine - Pro Demo
echo ========================================
echo   KHỞI ĐỘNG DEMO ENGINE (demo_s2.py)
echo ========================================
echo.
echo Đang tìm địa chỉ IP của máy tính...
echo.

for /f "tokens=2 delims=:" %%a in ('ipconfig ^| findstr /c:"IPv4"') do (
    set IP=%%a
    goto :found
)
:found
set IP=%IP:~1%

echo Địa chỉ IP nội bộ (LAN): %IP%
echo.
echo ========================================
echo   LINK TRUY CẬP NHANH
echo ========================================
echo.
echo Trên máy này:     http://localhost:8501
echo.
echo Trên máy khác:    http://%IP%:8501
echo.
echo ========================================
echo.
echo Đang khởi động Streamlit server với file demo_s2.py...
echo Nhấn Ctrl+C để dừng server.
echo.

streamlit run demo_s2.py --server.address 0.0.0.0 --server.port 8501

pause
