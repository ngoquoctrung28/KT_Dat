@echo off
chcp 65001 >nul
title Mo Firewall cho Streamlit
color 0E

echo.
echo ========================================
echo   MO FIREWALL CHO STREAMLIT
echo ========================================
echo.
echo Script nay se mo port 8501 trong Windows Firewall
echo.
echo [CANH BAO] Can quyen Administrator!
echo.
pause

echo.
echo Dang mo Firewall...
echo.

REM Tạo rule mới cho port 8501
netsh advfirewall firewall add rule name="Streamlit Port 8501" dir=in action=allow protocol=TCP localport=8501 >nul 2>&1

if errorlevel 1 (
    echo [LOI] Khong the mo Firewall!
    echo Vui long chay file nay voi quyen Administrator:
    echo   - Click chuot phai vao file
    echo   - Chon "Run as administrator"
    pause
    exit
) else (
    echo [THANH CONG] Da mo port 8501 trong Firewall!
    echo.
    echo Ban co the chay server ngay bay gio.
    echo.
)

pause
